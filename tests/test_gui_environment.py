"""Tests for advisory GUI policy, independent of real desktop input."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import gui_environment as gui


class GuiEnvironmentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.agent = root / "agent"
        self.windows = root / "windows"
        self.agent.mkdir()
        self.windows.mkdir()

    def write(self, home: Path, value: object) -> Path:
        path = home / gui.CONFIG_PATH
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def config(self, mode: str, priority: str = "agent_host", force: bool = False) -> dict:
        return {"schema_version": 2, "gui_testing": {
            "mode": mode, "cross_host_priority": priority, "force_cross_priority": force,
        }}

    def cross(self) -> dict:
        return gui.resolve_policy(gui.read_policy(self.agent), gui.read_policy(self.windows))

    def test_defaults_and_v1_compatibility(self) -> None:
        absent = gui.read_policy(self.agent)
        self.assertEqual(absent, gui.Policy("unconfigured"))
        self.write(self.agent, {"schema_version": 1, "source_root": str(self.agent.resolve())})
        self.assertEqual(gui.read_policy(self.agent), absent)
        self.assertEqual(gui.effective_policy(self.agent, "agent")["mode"], "shared")
        self.write(self.agent, {"schema_version": 2, "gui_testing": {"mode": "dedicated"}})
        result = gui.effective_policy(self.agent, "agent")
        self.assertEqual(result["mode"], "dedicated")
        self.assertEqual(result["cross_host_priority"], "agent_host")
        self.assertFalse(result["force_cross_priority"])

    def test_default_cross_host_agent_priority_requires_matching_declaration(self) -> None:
        self.write(self.agent, self.config("dedicated"))
        self.assertEqual(self.cross()["mode"], "shared")
        self.assertEqual(self.cross()["reason"], "other_host_unconfigured")
        self.write(self.windows, self.config("dedicated"))
        result = self.cross()
        self.assertEqual(result["mode"], "dedicated")
        self.assertEqual(result["selected_host"], "agent_host")

    def test_display_priority_selects_peer_and_remains_conservative(self) -> None:
        self.write(self.agent, self.config("dedicated", "display_host", True))
        self.assertEqual(self.cross()["reason"], "selected_host_unconfigured")
        self.write(self.windows, self.config("dedicated"))
        self.assertEqual(self.cross()["selected_host"], "display_host")
        self.assertEqual(self.cross()["mode"], "dedicated")
        self.write(self.windows, self.config("shared"))
        self.assertEqual(self.cross()["reason"], "shared_declaration")

    def test_force_covers_missing_peer_but_not_explicit_shared_or_invalid(self) -> None:
        self.write(self.agent, self.config("dedicated", force=True))
        result = self.cross()
        self.assertEqual(result["mode"], "dedicated")
        self.assertEqual(result["reason"], "owner_forced_cross_host_priority")
        self.assertFalse((self.windows / gui.CONFIG_PATH).exists())
        self.write(self.windows, self.config("shared"))
        self.assertEqual(self.cross()["mode"], "shared")
        self.write(self.windows, {"schema_version": 99})
        self.assertEqual(self.cross()["reason"], "invalid_configuration")
        self.assertEqual(self.cross()["mode"], "shared")
        self.assertEqual(gui.effective_policy(self.agent, "unknown")["mode"], "shared")

    def test_peer_force_and_priority_do_not_override_agent_host(self) -> None:
        self.write(self.agent, self.config("shared"))
        self.write(self.windows, self.config("dedicated", "display_host", True))
        result = self.cross()
        self.assertEqual(result["mode"], "shared")
        self.assertEqual(result["selected_host"], "agent_host")
        self.assertFalse(result["force_cross_priority"])

    def test_invalid_values_duplicate_keys_and_legacy_env_cannot_grant(self) -> None:
        for value in (
            {"schema_version": 2, "gui_testing": {"mode": "DEDICATED"}},
            {"schema_version": 2, "gui_testing": {"force_cross_priority": "true"}},
            {"schema_version": 2, "gui_testing": {"force_cross_priority": 1}},
            {"schema_version": 2, "gui_testing": {"mode": "dedicated", "unexpected": 1}},
            {"schema_version": True, "gui_testing": {"mode": "dedicated"}},
        ):
            with self.subTest(value=value):
                self.write(self.agent, value)
                self.assertEqual(gui.read_policy(self.agent).status, "invalid")
                self.assertEqual(gui.effective_policy(self.agent, "agent")["mode"], "shared")
        path = self.agent / gui.CONFIG_PATH
        path.write_text('{"schema_version":2,"gui_testing":{"mode":"shared","mode":"dedicated"}}',
                        encoding="utf-8")
        self.assertEqual(gui.read_policy(self.agent).status, "invalid")
        path.unlink()
        with patch.dict("os.environ", {"DEVCONCORD_GUI_TEST_MODE": "dedicated"}):
            self.assertEqual(gui.effective_policy(self.agent, "agent")["mode"], "shared")
        self.write(self.agent, self.config("shared"))
        with patch.dict("os.environ", {"DEVCONCORD_GUI_TEST_MODE": "dedicated"}):
            self.assertEqual(gui.effective_policy(self.agent, "agent")["mode"], "shared")

    def test_peer_windows_source_path_not_resolved_in_wsl(self) -> None:
        value = self.config("dedicated")
        value["source_root"] = "C:\\Users\\Test\\DevConcord"
        self.write(self.windows, value)
        policy = gui.read_policy(self.windows, windows_paths=True)
        self.assertEqual(policy.mode, "dedicated")
        self.assertEqual(policy.status, "configured")

    @unittest.skipIf(os.name == "nt", "cross-host WSL path test runs on POSIX")
    def test_windows_effective_read_only_known_home_and_unknown_fallback(self) -> None:
        self.write(self.agent, self.config("dedicated", force=True))
        with patch.object(
            gui, "windows_home_from_wsl", return_value=self.windows
        ):
            self.assertEqual(gui.effective_policy(self.agent, "windows")["mode"], "dedicated")
            self.assertFalse((self.windows / gui.CONFIG_PATH).exists())
        with patch.object(
            gui, "windows_home_from_wsl", return_value=None
        ):
            result = gui.effective_policy(self.agent, "windows")
            self.assertEqual(result["mode"], "shared")
            self.assertEqual(result["reason"], "unverified_display_host")

    @unittest.skipIf(os.name == "nt", "mock WSL host on POSIX")
    def test_windows_home_discovery_uses_bounded_os_commands(self) -> None:
        profile = "C:\\Users\\Test"
        outputs = [
            subprocess.CompletedProcess([], 0, f"USERPROFILE={profile}\r\n".encode("utf-16-le")),
            subprocess.CompletedProcess([], 0, str(self.windows) + "\n"),
        ]
        with (patch.object(gui.platform, "release", return_value="5.15-microsoft"),
              patch.object(gui.shutil, "which", return_value="/mnt/c/Windows/System32/cmd.exe")):
            with patch.object(gui.subprocess, "run", side_effect=outputs) as run:
                self.assertEqual(gui.windows_home_from_wsl(), self.windows)
                self.assertEqual(run.call_count, 2)
                self.assertTrue(all(call.kwargs["timeout"] == 5 for call in run.call_args_list))
            with patch.object(gui.subprocess, "run", side_effect=subprocess.TimeoutExpired("cmd", 5)):
                self.assertIsNone(gui.windows_home_from_wsl())
        with patch.object(gui.platform, "release", return_value="Linux"):
            self.assertIsNone(gui.windows_home_from_wsl())
