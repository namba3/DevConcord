"""Regression checks for the repository's specific documentation boundaries.

These checks guard known paths and the previous leakage, not the semantic
quality of arbitrary documentation or actual agent compliance.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


class DocumentationBoundaryTests(unittest.TestCase):
    def test_dependency_guide_is_reusable(self) -> None:
        guide = read("docs/common/dependency-maintenance.md")
        for own_detail in (
            "DevConcord自身の設定",
            "../../.github/dependabot.yml",
            "../../.github/workflows/dependency-audit.yml",
            "GHSA-238p-pmpm-9mq7",
            "今回の導入に伴い",
        ):
            with self.subTest(own_detail=own_detail):
                self.assertNotIn(own_detail, guide)
        self.assertIn("Security Update Fast Path", guide)

    def test_maintainer_guide_is_discoverable_and_not_shared_guidance(self) -> None:
        maintainer = read("maintenance/README.md")
        self.assertIn("導入先プロジェクトへ配布・同期する共通規約ではありません", maintainer)
        for path in (
            ".github/dependabot.yml",
            ".github/workflows/dependency-audit.yml",
            "requirements-bootstrap.txt",
            "package-lock.json",
        ):
            self.assertTrue((ROOT / path).is_file())
            self.assertIn(f"](../{path})", maintainer)
        self.assertIn("maintenance/README.md", read("README.md"))
        self.assertIn("../maintenance/README.md", read("docs/README.md"))
        self.assertIn("../maintenance/README.md", read("docs/getting-started.md"))

    def test_report_exception_and_shared_boundary_reach_agent_contracts(self) -> None:
        guide = read("docs/common/documentation-design.md")
        self.assertIn("正式レポート", guide)
        self.assertIn("共通ガイドとプロジェクト固有情報の分離", guide)
        shared = read(".agents/skills/devconcord/references/shared-contracts.md")
        self.assertIn("formal report deliverables", shared)
        self.assertIn("Separate reusable guidance from project-specific", shared)
        for path in ("AGENTS.md", "REVIEW.md"):
            with self.subTest(path=path):
                body = read(path)
                self.assertIn("正式レポート", body)
                self.assertIn("共通ガイド", body)
