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

    def test_isolated_experimentation_reaches_agent_and_review_guidance(self) -> None:
        """Guard the repository's named rule and permission/evidence boundaries."""
        guide = read("docs/common/isolated-experimentation.md")
        for term in (
            "uv", "Docker / Podman", "sudo", "rootless", "専用VM",
            "ホストのsudo", "明示承認", "`--privileged`",
            "ホストソケット", "秘密情報", "読取専用", "一括削除しない",
            "コンテナのLinuxの成功はWindowsネイティブ",
            "専用", "未検証",
        ):
            with self.subTest(term=term):
                self.assertIn(term, guide)
        for path in (
            "README.md", "AGENTS.md", "REVIEW.md", "docs/README.md",
            "docs/terminology.md", "docs/common/ai-assisted-development.md",
            "docs/common/ai-development-quick-reference.md",
            "docs/common/environment-reproducibility.md",
            "docs/common/non-intrusive-testing.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/reviews-md.md",
            ".agents/skills/devconcord/references/modules/lifecycle/"
            "devconcord-dependency-governance/module.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-test-design/module.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-root-cause-analysis/module.md",
        ):
            with self.subTest(path=path):
                self.assertIn("Isolated Experimentation", read(path))

    def test_environment_reproducibility_reaches_canonical_guidance(self) -> None:
        """Guard the shared prerequisite rule and its discoverable references."""
        guide = read("docs/common/environment-reproducibility.md")
        for term in (
            "Cargo.toml", "Cargo.lock", "pyproject.toml", "uv.lock",
            "requirements.txt", "uv sync --locked", "OSパッケージ", "FFmpeg",
            "開発／ビルド／テスト／実行／配布", "クリーン環境", "未検証",
            "同じ変更単位", "手書き転載しない", "無断変更の許可ではない",
        ):
            with self.subTest(term=term):
                self.assertIn(term, guide)
        for path in (
            "README.md", "AGENTS.md", "REVIEW.md", "docs/README.md",
            "docs/terminology.md", "docs/common/documentation-design.md",
            "docs/common/dependency-maintenance.md",
            "docs/common/ai-assisted-development.md",
            "docs/common/ai-development-quick-reference.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/lifecycle/"
            "devconcord-dependency-governance/module.md",
            ".agents/skills/devconcord/references/modules/quality/"
            "devconcord-documentation-architecture/module.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/reviews-md.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-bootstrap-from-design/references/workflow.md",
        ):
            with self.subTest(path=path):
                self.assertIn("Environment Reproducibility", read(path))

    def test_visual_design_as_code_reaches_design_and_review(self) -> None:
        guide = read("docs/common/visual-design-as-code.md")
        for phrase in ("画面設計・ワイヤーフレーム・静的レイアウト | SVG",
                       "操作可能なモックアップ | HTML/CSS",
                       "MermaidまたはSVG",
                       "独立した正本を作らない",
                       "実アプリの起動・視覚検証"):
            self.assertIn(phrase, guide)
        for path in (
            "AGENTS.md", "REVIEW.md", "docs/README.md", "docs/terminology.md",
            "docs/common/documentation-design.md",
            "docs/common/ai-assisted-development.md",
            "docs/common/ai-development-quick-reference.md",
            "docs/application-design/ui-ux-guide.md",
            "docs/application-design/ui-ux-quick-reference.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/design/"
            "devconcord-ux-functional-design/module.md",
            ".agents/skills/devconcord/references/modules/quality/"
            "devconcord-documentation-architecture/module.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/reviews-md.md",
        ):
            with self.subTest(path=path):
                self.assertIn("Visual Design as Code", read(path))

    def test_ui_component_catalog_reaches_gui_design_and_product_review(self) -> None:
        guide = read("docs/application-design/ui-component-catalog.md")
        for term in ("UI Component Catalog", "画面横断", "再利用", "同期", "実コンポーネント", "Product Review Loop"):
            self.assertIn(term, guide)
        for path in (
            "AGENTS.md", "REVIEW.md", "docs/README.md", "docs/terminology.md",
            "docs/application-design/ui-ux-guide.md",
            "docs/application-design/ui-ux-quick-reference.md",
            "docs/common/holistic-product-design.md", "docs/common/visual-design-as-code.md",
            "docs/common/ai-development-quick-reference.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/design/"
            "devconcord-ux-functional-design/module.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-product-review/module.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/reviews-md.md",
        ):
            with self.subTest(path=path):
                self.assertIn("UI Component Catalog", read(path))
        for name in ("README.md", "component-states.svg", "component-gallery.html"):
            self.assertTrue((ROOT / "docs/application-design/examples/ui-component-catalog" / name).is_file())

    def test_non_intrusive_testing_policy_reaches_guidance_and_review(self) -> None:
        """Guard the shared/dedicated contract and its distribution paths."""
        guide = read("docs/common/non-intrusive-testing.md")
        for term in (
            "`shared`（共有作業環境・既定）",
            "`dedicated`（専用開発環境）",
            "未設定・未知値は `shared`",
            "エージェント自身が都合よく `dedicated` に変更してはならない",
            "どちらかが明示的に `shared` なら共有扱い",
            "実アプリを起動した画面を確認する標準",
            "OSの入力制御やDevConcordによる強制隔離を実装するコマンドではない",
        ):
            with self.subTest(term=term):
                self.assertIn(term, guide)
        paths = (
            "AGENTS.md",
            "REVIEW.md",
            "docs/common/ai-development-quick-reference.md",
            "docs/application-design/ui-ux-guide.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/reviews-md.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-test-design/module.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-product-review/module.md",
        )
        for path in paths:
            with self.subTest(path=path):
                body = read(path)
                for name in ("Non-Intrusive Testing", "`shared`", "`dedicated`"):
                    self.assertIn(name, body)
        self.assertIn("common/non-intrusive-testing.md", read("docs/README.md"))
        for path in (
            "AGENTS.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
        ):
            with self.subTest(path=path):
                self.assertIn("config.json", read(path))
                self.assertIn("force_cross_priority", read(path))

    def test_platform_specific_gui_isolation_policy_reaches_agents(self) -> None:
        """Guard the first-choice methods, scope of permission, and fallback."""
        guide = read("docs/common/non-intrusive-testing.md")
        for phrase in (
            "Xvfbを第一選択として強く推奨",
            "個別許可なしで自由に行える",
            "ホスト自体の `shared` は変更せず",
            "共有デスクトップへの自動フォールバックは禁止",
            "Windows標準の仮想デスクトップはXvfbに相当する独立した入力サーバーではない",
            "WSLから起動するWindowsバイナリにもこの規則を適用",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, guide)
        for path in (
            "AGENTS.md",
            "REVIEW.md",
            "docs/common/ai-development-quick-reference.md",
            "docs/application-design/ui-ux-guide.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/reviews-md.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-test-design/module.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-product-review/module.md",
        ):
            with self.subTest(path=path):
                body = read(path)
                self.assertIn("Xvfb", body)
                self.assertTrue("仮想デスクトップ" in body or "virtual desktop" in body)

    def test_headless_web_ui_policy_reaches_agent_guidance(self) -> None:
        """Headless verification is independent of desktop mode, not a security bypass."""
        guide = read("docs/common/non-intrusive-testing.md")
        for term in (
            "Headless Chrome / Edge",
            "隔離されたHeadlessブラウザー内のGUI操作を個別許可なしで自由に行える",
            "WindowsのWeb UIでも仮想デスクトップは不要",
            "利用者の通常プロファイル",
            "共有デスクトップへの自動フォールバックは禁止",
            "WebView2ホスト統合",
            "セキュリティサンドボックスとみなさない",
        ):
            with self.subTest(term=term):
                self.assertIn(term, guide)
        paths = (
            "AGENTS.md",
            "REVIEW.md",
            "docs/common/ai-assisted-development.md",
            "docs/common/ai-development-quick-reference.md",
            "docs/common/holistic-product-design.md",
            "docs/application-design/ui-ux-guide.md",
            "docs/application-design/ui-ux-quick-reference.md",
            "docs/getting-started.md",
            "docs/agent-skills.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-adopt-guidance/references/workflow.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-sync-guidance/references/workflow.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/module.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/reviews-md.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-test-design/module.md",
            ".agents/skills/devconcord/references/modules/verification/"
            "devconcord-product-review/module.md",
        )
        for path in paths:
            with self.subTest(path=path):
                body = read(path)
                self.assertIn("Headless Chrome / Edge", body)
                self.assertIn("Playwright", body)

    def test_gui_settings_host_priority_contract_is_distributed(self) -> None:
        guide = read("docs/common/non-intrusive-testing.md")
        for term in (
            "config set-gui-testing",
            "config gui-effective --display-host windows",
            "cross_host_priority",
            "force_cross_priority",
            "優先側未設定",
            "表示先不明",
            "明示的な `shared`",
        ):
            with self.subTest(term=term):
                self.assertIn(term, guide)
        for path in (
            "AGENTS.md",
            "REVIEW.md",
            ".agents/skills/devconcord/references/shared-contracts.md",
            ".agents/skills/devconcord/references/modules/management/"
            "devconcord-generate-agent-guidance/references/agents-md.md",
        ):
            with self.subTest(path=path):
                self.assertIn("gui_testing", read(path))
                self.assertIn("force_cross_priority", read(path))
