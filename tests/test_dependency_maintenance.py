"""Check DevConcord's own update/audit wiring, not actual scanner outcomes."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def read_yaml(path: str) -> dict:
    # GitHub Actions 'on' must remain a string, not a YAML 1.1 boolean.
    return yaml.load((ROOT / path).read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


class DependencyMaintenanceTests(unittest.TestCase):
    def test_update_ecosystems_are_weekly_prs(self) -> None:
        config = read_yaml(".github/dependabot.yml")
        self.assertEqual(config["version"], "2")
        updates = {entry["package-ecosystem"]: entry for entry in config["updates"]}
        self.assertEqual(set(updates), {"pip", "npm", "github-actions"})
        for entry in updates.values():
            self.assertEqual(entry["directory"], "/")
            self.assertEqual(entry["schedule"]["interval"], "weekly")
            self.assertGreater(int(entry["open-pull-requests-limit"]), 0)
            # Security updates are not disabled by targeting a different branch.
            self.assertNotIn("target-branch", entry)
            self.assertNotIn("ignore", entry)

    def test_audit_is_independent_read_only_and_triggered_on_inputs(self) -> None:
        workflow = read_yaml(".github/workflows/dependency-audit.yml")
        triggers = workflow["on"]
        self.assertNotIn("pull_request_target", triggers)
        self.assertEqual(set(triggers), {"pull_request", "push", "schedule", "workflow_dispatch"})
        self.assertRegex(triggers["schedule"][0]["cron"], r"^\d+ \d+ \* \* \*$")
        for event in ("pull_request", "push"):
            for path in ("requirements-*.txt", "package.json", "package-lock.json",
                         ".github/workflows/dependency-audit.yml", ".github/dependabot.yml"):
                self.assertIn(path, triggers[event]["paths"])
        self.assertEqual(workflow["permissions"], {"contents": "read"})
        self.assertEqual(set(workflow["jobs"]), {"python-dependency-audit", "node-dependency-audit"})
        commands = []
        for job in workflow["jobs"].values():
            self.assertNotIn("continue-on-error", job)
            for step in job["steps"]:
                self.assertNotIn("continue-on-error", step)
                if "uses" in step:
                    self.assertRegex(step["uses"], r"@[0-9a-f]{40}$")
                if step.get("uses", "").startswith("actions/checkout@"):
                    self.assertEqual(step["with"]["persist-credentials"], "false")
                commands.append(step.get("run", ""))
        commands = "\n".join(commands)
        self.assertIn("python -m venv", commands)
        self.assertIn("requirements-audit.txt", commands)
        self.assertIn("requirements-bootstrap.txt", commands)
        bootstrap = (ROOT / "requirements-bootstrap.txt").read_text(encoding="utf-8")
        self.assertRegex(bootstrap, r"(?m)^pip==\d+\.\d+\.\d+$")
        docs_jobs = read_yaml(".github/workflows/docs.yml")["jobs"]
        docs_commands = "\n".join(step.get("run", "") for step in docs_jobs["python-validation"]["steps"])
        self.assertIn("requirements-bootstrap.txt", docs_commands)
        self.assertIn("pip_audit --strict --requirement requirements-dev.txt", commands)
        self.assertIn("pip_audit --strict\n", commands)
        self.assertIn("npm audit --audit-level=low", commands)
        for forbidden in ("--ignore-vuln", "--fix", "--force", "|| true", "--omit=dev"):
            self.assertNotIn(forbidden, commands)

    def test_npm_lock_and_security_override_are_reproducible(self) -> None:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))
        self.assertTrue(package["private"])
        self.assertEqual(package["devDependencies"], lock["packages"][""]["devDependencies"])
        version = package["devDependencies"]["markdownlint-cli2"]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertEqual(lock["packages"]["node_modules/markdownlint-cli2"]["version"], version)
        # The override is deliberately scoped to the affected parent. If
        # upstream resolves a fixed version naturally, remove this override
        # and adapt the test instead of retaining a redundant pin.
        overrides = package.get("overrides", {})
        if "micromark-extension-math" in overrides:
            self.assertEqual(set(overrides["micromark-extension-math"]), {"katex"})
            fixed = overrides["micromark-extension-math"]["katex"]
            matching = [data["version"] for name, data in lock["packages"].items()
                        if name == "node_modules/katex" or name.endswith("/node_modules/katex")]
            self.assertTrue(matching)
            self.assertTrue(all(version == fixed for version in matching))
            self.assertGreaterEqual(tuple(map(int, fixed.split("."))), (0, 18, 2))
        workflow = read_yaml(".github/workflows/docs.yml")
        commands = "\n".join(step.get("run", "") for step in workflow["jobs"]["markdownlint"]["steps"])
        self.assertIn("npm ci --ignore-scripts", commands)
        self.assertIn("npm run lint:markdown", commands)
        self.assertIn("math-rendering.test.mjs", commands)

    def test_maintenance_contract_reaches_normal_work_and_review(self) -> None:
        paths = (
            "AGENTS.md", "REVIEW.md", "docs/common/dependency-maintenance.md",
            "docs/common/ai-development-quick-reference.md",
            ".agents/skills/devconcord/references/modules/lifecycle/devconcord-dependency-governance/module.md",
            ".agents/skills/devconcord/references/modules/development/devconcord-development-orchestration/references/workflow.md",
            ".agents/skills/devconcord/references/modules/development/devconcord-issue-driven-development/references/workflow.md",
        )
        for path in paths:
            with self.subTest(path=path):
                body = " ".join((ROOT / path).read_text(encoding="utf-8").split())
                self.assertIn("Dependency Maintenance", body)
                self.assertIn("Security Update Fast Path", body)
