"""Read and resolve host-local GUI policy without launching a GUI.

The result is an advisory declaration; it does not verify or enforce the
actual display/input boundary or override a user's explicit restrictions.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path, PureWindowsPath
import platform
import shutil
import stat
import subprocess
from typing import Any

CONFIG_PATH = Path(".devconcord") / "config.json"
MODES = ("shared", "dedicated")
PRIORITIES = ("agent_host", "display_host")
DEFAULT_GUI_TESTING = {
    "mode": "shared",
    "cross_host_priority": "agent_host",
    "force_cross_priority": False,
}


class ConfigError(ValueError):
    """Invalid or unreadable user configuration."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ConfigError(f"invalid user DevConcord config: duplicate key {key}")
        result[key] = value
    return result


def _normalize_gui_testing(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) - set(DEFAULT_GUI_TESTING):
        raise ConfigError("invalid user DevConcord config: unknown gui_testing fields")
    result = DEFAULT_GUI_TESTING | value
    if (result["mode"] not in MODES
            or result["cross_host_priority"] not in PRIORITIES
            or type(result["force_cross_priority"]) is not bool):
        raise ConfigError("invalid user DevConcord config: invalid gui_testing value")
    return result


def parse_config(text: str, *, windows_paths: bool = False) -> dict[str, Any]:
    """Accept the v1 source-only schema and v2 combined schema.

    Validate source path syntax, but do not resolve or access the source
    checkout. A peer's Windows path is not interpreted as a POSIX path.
    """
    try:
        value = json.loads(text, object_pairs_hook=_unique_object)
    except (ValueError, TypeError) as error:
        raise ConfigError(f"invalid user DevConcord config: {error}") from error
    if not isinstance(value, dict) or type(value.get("schema_version")) is not int:
        raise ConfigError("invalid user DevConcord config: missing schema_version")
    version = value["schema_version"]
    if version == 1:
        if set(value) != {"schema_version", "source_root"}:
            raise ConfigError("invalid user DevConcord config: expected schema_version 1 source_root")
        source = value["source_root"]
        if not isinstance(source, str):
            raise ConfigError("invalid user DevConcord config: source_root must be an absolute path")
    elif version == 2:
        if set(value) - {"schema_version", "source_root", "gui_testing"} or "gui_testing" not in value:
            raise ConfigError("invalid user DevConcord config: expected schema_version 2 gui_testing")
        source = value.get("source_root")
        value["gui_testing"] = _normalize_gui_testing(value["gui_testing"])
    else:
        raise ConfigError("invalid user DevConcord config: unsupported schema_version")
    path_type = PureWindowsPath if windows_paths else Path
    if source is not None and (
        not isinstance(source, str) or "\0" in source or not path_type(source).is_absolute()
    ):
        raise ConfigError("invalid user DevConcord config: source_root must be an absolute path")
    return value


def _check_regular(path: Path, *, directory: bool) -> bool:
    """Return false only for a genuinely absent entry; do not follow redirects."""
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return False
    except OSError as error:
        raise ConfigError(f"cannot access user DevConcord config ({type(error).__name__})") from error
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ConfigError("user DevConcord config path must not be a symlink or junction")
    if not (stat.S_ISDIR(mode) if directory else stat.S_ISREG(mode)):
        raise ConfigError("user DevConcord config path has an unexpected file type")
    return True


def read_config(home: Path, *, windows_paths: bool = False) -> dict[str, Any] | None:
    """Read only the identified local/peer user home, never project paths."""
    if not _check_regular(home, directory=True):
        raise ConfigError("identified user home does not exist")
    path = home / CONFIG_PATH
    if not _check_regular(path.parent, directory=True) or not _check_regular(path, directory=False):
        return None
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise ConfigError(f"cannot read user DevConcord config ({type(error).__name__})") from error
    return parse_config(content, windows_paths=windows_paths)


@dataclass(frozen=True)
class Policy:
    """Snapshot of a host's declaration; missing and invalid are distinct."""

    status: str
    mode: str = "shared"
    cross_host_priority: str = "agent_host"
    force_cross_priority: bool = False


def read_policy(home: Path, *, windows_paths: bool = False) -> Policy:
    try:
        config = read_config(home, windows_paths=windows_paths)
    except (ConfigError, OSError, UnicodeError):
        return Policy("invalid")
    if config is None or "gui_testing" not in config:
        return Policy("unconfigured")
    return Policy("configured", **config["gui_testing"])


def resolve_policy(agent: Policy, display: Policy | None, *, same_host: bool = False) -> dict[str, Any]:
    """Resolve an owner-declared policy for an identified endpoint.

    Routing priority/force come only from the agent host. A known shared
    declaration, invalid config or unverified destination never grants
    foreground access. Force can cover a known display host with no GUI
    declaration; it cannot turn an unknown or explicitly shared endpoint
    into a dedicated one.
    """
    priority = agent.cross_host_priority
    force = agent.force_cross_priority
    selected = agent if same_host or priority == "agent_host" else display
    result: dict[str, Any] = {
        "mode": "shared",
        "cross_host_priority": priority,
        "force_cross_priority": force,
        "selected_host": "agent_host" if same_host else priority,
        "agent_status": agent.status,
        "display_status": agent.status if same_host else (
            display.status if display else "unknown"
        ),
        "reason": "unconfigured_or_unknown",
    }
    if same_host:
        if agent.status == "configured":
            result.update(mode=agent.mode, reason="local_declaration")
        elif agent.status == "invalid":
            result["reason"] = "invalid_configuration"
        return result
    if display is None:
        result["reason"] = "unverified_display_host"
        return result
    if any(p.status == "invalid" for p in (agent, display)):
        result["reason"] = "invalid_configuration"
        return result
    if any(p.status == "configured" and p.mode == "shared" for p in (agent, display)):
        result["reason"] = "shared_declaration"
        return result
    if selected is None or selected.status != "configured":
        result["reason"] = "selected_host_unconfigured"
        return result
    other = display if priority == "agent_host" else agent
    if other.status == "configured":
        result.update(mode=selected.mode, reason="matching_declarations")
    elif force and agent.status == "configured" and other.status == "unconfigured":
        result.update(mode=selected.mode, reason="owner_forced_cross_host_priority")
    else:
        result["reason"] = "other_host_unconfigured"
    return result


def windows_home_from_wsl() -> Path | None:
    """Identify the active WSL Windows user's profile without switching a desktop.

    Query only an absolute Windows System32 cmd.exe and the WSL path converter.
    No GUI is launched or settings changed. Failure is not proof of absence.
    """
    if os.name != "posix" or "microsoft" not in platform.release().lower():
        return None
    cmd = shutil.which("cmd.exe")
    if not cmd:
        return None
    cmd_path = Path(cmd)
    if not cmd_path.is_absolute() or [p.lower() for p in cmd_path.parts[-3:]] != [
        "windows", "system32", "cmd.exe",
    ]:
        return None
    try:
        # /u emits UTF-16LE; "set USERPROFILE" avoids shell expansion of profile text.
        result = subprocess.run(
            [str(cmd_path), "/d", "/u", "/c", "set", "USERPROFILE"],
            capture_output=True, check=True, timeout=5,
        )
        profiles = [
            line.partition("=")[2]
            for line in result.stdout.decode("utf-16-le").lstrip("\ufeff").splitlines()
            if line.partition("=")[0].upper() == "USERPROFILE"
        ]
        if len(profiles) != 1 or not PureWindowsPath(profiles[0]).is_absolute():
            return None
        converted = subprocess.run(
            ["/usr/bin/wslpath", "-u", profiles[0]],
            capture_output=True, text=True, encoding="utf-8", check=True, timeout=5,
        ).stdout.strip()
        path = Path(converted)
        if not converted or not path.is_absolute() or not path.is_dir():
            return None
        return path
    except (OSError, UnicodeError, ValueError, subprocess.SubprocessError):
        return None


def effective_policy(home: Path, display_host: str) -> dict[str, Any]:
    """A read-only preflight; caller must identify the actual GUI destination."""
    agent = read_policy(home)
    if display_host == "agent" or (display_host == "windows" and os.name == "nt"):
        return resolve_policy(agent, agent, same_host=True)
    if display_host == "windows":
        display_home = windows_home_from_wsl()
        if display_home is not None:
            return resolve_policy(agent, read_policy(display_home, windows_paths=True))
    return resolve_policy(agent, None)
