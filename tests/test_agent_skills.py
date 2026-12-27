from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scripts.agent_skills import (
    _portable_skill_fingerprint,
    validate_official_skill_names,
    validate_skill_directory,
    validate_skill_roots,
)


ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / ".agents" / "skills"
PACKAGE = SKILLS_ROOT / "devconcord"
MODULES = PACKAGE / "references" / "modules"
EXPECTED_MODULES = {
    "design": {
        "devconcord-design-orchestration",
        "devconcord-ux-functional-design",
    },
    "quality": {
        "devconcord-design-performance",
        "devconcord-design-robustness",
        "devconcord-design-replaceability",
        "devconcord-design-security",
        "devconcord-observability-design",
        "devconcord-documentation-architecture",
    },
    "development": {
        "devconcord-development-orchestration",
        "devconcord-issue-driven-development",
        "devconcord-implementation-planning",
        "devconcord-decision-resolution",
        "devconcord-evolution-intake",
    },
    "verification": {
        "devconcord-test-design",
        "devconcord-repository-review",
        "devconcord-gap-analysis",
        "devconcord-product-review",
        "devconcord-root-cause-analysis",
    },
    "lifecycle": {
        "devconcord-compatibility-migration",
        "devconcord-release-engineering",
        "devconcord-dependency-governance",
    },
    "management": {
        "devconcord-bootstrap-from-design",
        "devconcord-adopt-guidance",
        "devconcord-sync-guidance",
        "devconcord-generate-agent-guidance",
        "devconcord-reference",
        "devconcord-issue-management",
    },
    "evaluation": {"devconcord-agent-behavior-evaluation"},
}


def module(category: str, name: str) -> Path:
    return MODULES / category / name / "module.md"


class UnifiedSkillArchitectureTests(unittest.TestCase):
    def test_product_review_is_connected_and_bounded(self) -> None:
        review = module("verification", "devconcord-product-review").read_text(encoding="utf-8")
        orchestration = module("development", "devconcord-development-orchestration")
        workflow = (orchestration.parent / "references" / "workflow.md").read_text(encoding="utf-8")
        core = (ROOT / "docs/common/holistic-product-design.md").read_text(encoding="utf-8")
        for phrase in ("read-only", "5–10", "tabs", "modal", "independent windows",
                       "actual changed product", "unverified", "implementation authority"):
            self.assertIn(phrase, review)
        for phrase in ("5–10", "at start", "before the final report",
                       "do not extend the authorized work budget", "current equivalent"):
            self.assertIn(phrase, " ".join(workflow.split()))
        batch = (module("development", "devconcord-issue-driven-development").parent
                 / "references" / "workflow.md").read_text(encoding="utf-8")
        for phrase in ("Product Review Loop", "5–10", "skip product-level", "safe stop"):
            self.assertIn(phrase, batch)
        for phrase in ("Issue Loop", "Product Review Loop", "タブ", "モーダル", "独立ウィンドウ",
                       "選択・スクロール", "既存の完成度10軸"):
            self.assertIn(phrase, core)
        for relative in ("AGENTS.md", "REVIEW.md", "docs/terminology.md",
                         "docs/common/ai-development-quick-reference.md"):
            self.assertIn("Holistic Product Design", (ROOT / relative).read_text(encoding="utf-8"))

    def test_terminology_design_is_integrated_and_official_names_match(self) -> None:
        # Contract presence and selected formal names only, not semantic correctness.
        paths = [ROOT / "AGENTS.md", ROOT / "REVIEW.md", ROOT / "README.md",
                 ROOT / "docs/common/ai-assisted-development.md",
                 ROOT / "docs/common/ai-development-quick-reference.md",
                 ROOT / "docs/common/terminology-design.md", ROOT / "docs/terminology.md",
                 PACKAGE / "references/shared-contracts.md",
                 module("verification", "devconcord-repository-review"),
                 module("verification", "devconcord-gap-analysis"),
                 module("quality", "devconcord-documentation-architecture"),
                 module("management", "devconcord-generate-agent-guidance").parent / "references/agents-md.md",
                 module("management", "devconcord-generate-agent-guidance").parent / "references/reviews-md.md"]
        for path in paths:
            with self.subTest(path=path):
                self.assertIn("Terminology by Design", path.read_text(encoding="utf-8"))
        # Scope the check to current guidance, not user projects or migration fixtures.
        normative = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "REVIEW.md",
                     *(ROOT / "docs").rglob("*.md"), *PACKAGE.rglob("*.md")]
        for path in normative:
            with self.subTest(formal_names=path):
                text = path.read_text(encoding="utf-8")
                for former in ("UI/UX-driven Functional Design", "Observability by Design",
                               "Documentation by Design", "Document as a Product"):
                    self.assertNotIn(former.casefold(), text.casefold())

    def test_warning_hygiene_is_risk_proportional_across_existing_guidance(self) -> None:
        common = (ROOT / "docs/common/ai-assisted-development.md").read_text(encoding="utf-8")
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        quick = (ROOT / "docs/common/ai-development-quick-reference.md").read_text(encoding="utf-8")
        review_criteria = (ROOT / "REVIEW.md").read_text(encoding="utf-8")
        integration = (ROOT / "tests/integration/README.md").read_text(encoding="utf-8")
        generation = module("management", "devconcord-generate-agent-guidance")
        generation_module = generation.read_text(encoding="utf-8").lower()
        agents_reference = (generation.parent / "references/agents-md.md").read_text(
            encoding="utf-8"
        ).lower()
        orchestration = module("development", "devconcord-development-orchestration")
        orchestration_text = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(orchestration.parent.rglob("*.md"))
        ).lower()
        issue = module("development", "devconcord-issue-driven-development")
        issue_text = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(issue.parent.rglob("*.md"))
        ).lower()
        repository_review = module("verification", "devconcord-repository-review").read_text(
            encoding="utf-8"
        ).lower()

        for phrase in (
            "### 10.5 warning hygiene & progressive remediation",
            "warning-as-error", "同じツールバージョン", "基準結果がない", "無関係な修正",
            "資源管理", "性能", "広域抑制", "既存の正当な抑制", "警告専用台帳", "新しい品質評価軸",
        ):
            with self.subTest(common_contract=phrase):
                self.assertIn(phrase.lower(), common.lower())
        for phrase in (
            "同じ変更内", "段階的に減らします", "安易な抑制",
            "利用者が編集", "レビュー専用生成", "プロジェクト規約",
        ):
            with self.subTest(generation_contract=phrase):
                self.assertIn(phrase.lower(), agents_reference)
        self.assertIn("equivalent warning policy", generation_module)
        self.assertIn("user edits as authoritative", generation_module)
        self.assertIn("reviews` mode never adds", generation_module)
        self.assertIn("same-unit remediation", orchestration_text)
        self.assertIn("finite work and repair budget", orchestration_text)
        self.assertIn("one issue per warning", issue_text)
        self.assertIn("same work unit", issue_text)
        self.assertIn("a warning without context does not prove a code defect", repository_review)
        self.assertIn("同じ変更内", quick)
        self.assertIn("#105-warning-hygiene-progressive-remediation", quick)
        self.assertIn("#105-warning-hygiene-progressive-remediation", agents)
        self.assertIn("devconcord evaluate agent", integration)
        self.assertIn("実行trace", integration)
        self.assertIn("実行不能ならその理由", integration)
        self.assertIn("severityだけで評価せず", review_criteria.lower())
        self.assertIn("局所抑制", review_criteria)

    def test_agent_guidance_subagent_default_is_optional_and_preserves_project_policy(self) -> None:
        management = module("management", "devconcord-generate-agent-guidance")
        module_text = management.read_text(encoding="utf-8").lower()
        agents_reference = (management.parent / "references" / "agents-md.md").read_text(
            encoding="utf-8"
        )
        normalized = " ".join(agents_reference.lower().split())
        for phrase in (
            "agents` / `both`モード", "既存`agents.md`", "明示指示", "プロジェクト規約", "意味から確認",
            "利用禁止", "条件付き利用", "並列数", "実行環境", "承認条件",
            "デフォルトを追加せず", "意味が曖昧", "編集後の内容を保ち",
            "追加metadataを作りません", "`reviews`単独", "独自のサブエージェント生成規則",
            "独立作業の並列化", "専門調査・独立レビュー", "追加トークン",
            "結果統合", "編集競合", "小規模な作業", "単独実行", "最終的な品質検証",
            "権限・承認境界",
        ):
            with self.subTest(guidance_contract=phrase):
                self.assertIn(phrase.lower(), normalized)
        self.assertIn("existing subagent policy", module_text)
        self.assertIn("user-edited generated text", module_text)
        self.assertIn("`reviews` mode never adds", module_text)

        bootstrap = module("management", "devconcord-bootstrap-from-design").parent / "references" / "workflow.md"
        adoption = module("management", "devconcord-adopt-guidance").parent / "references" / "workflow.md"
        for path in (bootstrap, adoption):
            with self.subTest(reusing_common_generation=path.parent.parent.name):
                self.assertIn("manage guidance", path.read_text(encoding="utf-8"))

    def test_natural_language_intents_route_without_expanding_authority(self) -> None:
        routing = (PACKAGE / "references" / "routing.md").read_text(encoding="utf-8")
        shared = (PACKAGE / "references" / "shared-contracts.md").read_text(encoding="utf-8")
        for phrase in (
            "next important issue in the existing tracker",
            "next few issues",
            "what is preventing this work",
            "open decision and recommend a choice",
            "Resume the interrupted work",
            "Stabilize quality without adding features",
        ):
            with self.subTest(intent=phrase):
                self.assertIn(phrase, routing)
        self.assertIn("select the smallest procedure", routing)
        self.assertIn("never grants broader edit", routing)
        self.assertIn("Inspect repository evidence before asking", shared)
        self.assertIn("routine workflow choice internally", shared)

    def test_shared_contracts_cover_canonical_updates_reporting_and_verification(self) -> None:
        shared = (PACKAGE / "references" / "shared-contracts.md").read_text(encoding="utf-8")
        for contract in (
            "update only canonical records",
            "report it as incomplete",
            "Omit empty sections",
            "Select local checks from the changed surfaces",
            "Keep broad CI regression coverage intact",
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, shared)
        decision = (MODULES / "development" / "devconcord-decision-resolution" / "references" / "workflow.md").read_text(encoding="utf-8")
        self.assertIn("Before escalating, finish safe, decision-changing inspection", decision)

    def test_quick_start_and_verification_guide_start_from_human_intent(self) -> None:
        quick = (ROOT / "docs/common/ai-development-quick-reference.md").read_text(encoding="utf-8")
        getting_started = (ROOT / "docs/getting-started.md").read_text(encoding="utf-8")
        self.assertIn("内部workflow名を覚える必要はありません", quick)
        self.assertIn("## 検証選択", quick)
        self.assertIn("CIの回帰検査", quick)
        self.assertIn("ふだんの開発を依頼する", getting_started)
        self.assertIn("承認済みの範囲で実装・検証", getting_started)

    def test_only_one_public_official_skill_is_discoverable(self) -> None:
        public = sorted(path.name for path in SKILLS_ROOT.iterdir() if (path / "SKILL.md").is_file())
        self.assertEqual(public, ["devconcord"])
        self.assertEqual(validate_official_skill_names(SKILLS_ROOT), [])
        self.assertEqual(validate_skill_directory(PACKAGE), [])
        self.assertEqual(validate_skill_roots([SKILLS_ROOT]), [])

    def test_review_guidance_uses_unified_logical_commands(self) -> None:
        review = (ROOT / "REVIEW.md").read_text(encoding="utf-8")
        routing = (PACKAGE / "references" / "routing.md").read_text(encoding="utf-8")
        section = review.split("## 指摘の基準", maxsplit=1)[1]
        guidance = section.split("\n## ", maxsplit=1)[0]
        for command in (
            "review repository",
            "review gap",
            "verify test-design",
            "develop implementation-plan",
            "quality security",
            "lifecycle compatibility",
            "lifecycle release",
            "lifecycle dependencies",
            "decide scan",
            "decide investigate",
            "decide compare",
            "decide recommend",
            "decide resolve",
            "develop unblock",
        ):
            self.assertIn(f"`devconcord {command}`", guidance)
            self.assertIn(f"`{command}`", routing)
        self.assertIn("公式公開Skillは `devconcord` の一つ", guidance)
        self.assertIn("Development Orchestrationの標準品質ゲートに追加せず", guidance)

    def test_reference_cli_uses_public_package_identity_for_all_internal_workflows(self) -> None:
        package_docs = list((PACKAGE / "references" / "modules").rglob("*.md"))
        security = module("quality", "devconcord-design-security").read_text(encoding="utf-8")
        self.assertIn("requesting workflow context", security)
        self.assertIn("--skill devconcord", security)
        self.assertNotIn("this workflow's name as `--skill`", security)
        for path in package_docs:
            text = path.read_text(encoding="utf-8").lower()
            self.assertNotRegex(
                text,
                r"(?:workflow|module)\s+name\s+as\s+`?--skill|`--skill`\s+(?:is|should be)\s+the\s+(?:workflow|module)",
                msg=str(path.relative_to(PACKAGE)),
            )

    def test_every_legacy_workflow_is_an_internal_module_without_skill_frontmatter(self) -> None:
        discovered = {
            category: {path.name for path in (MODULES / category).iterdir() if path.is_dir()}
            for category in EXPECTED_MODULES
        }
        self.assertEqual(discovered, EXPECTED_MODULES)
        for category, names in EXPECTED_MODULES.items():
            for name in names:
                with self.subTest(module=name):
                    path = module(category, name)
                    text = path.read_text(encoding="utf-8")
                    self.assertTrue(text.strip())
                    self.assertFalse(text.startswith("---\n"))
                    self.assertFalse((path.parent / "SKILL.md").exists())
        self.assertEqual(sum(map(len, discovered.values())), 28)

    def test_router_covers_explicit_commands_and_risk_proportional_selection(self) -> None:
        router = (PACKAGE / "references" / "routing.md").read_text(encoding="utf-8")
        skill = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")
        for command in (
            "design explore", "design create", "design evolve",
            "develop plan", "develop issue", "develop batch", "develop iterate", "develop stabilize",
            "decide scan", "decide investigate", "decide compare", "decide recommend",
            "decide resolve", "develop unblock",
            "evolution scan", "evolution evaluate", "evolution recommend",
            "evolution resolve", "evolution auto-intake",
            "review repository", "review impact", "review gap", "review product", "verify test-design",
            "diagnose root-cause", "quality performance", "quality robustness",
            "quality security", "quality replaceability", "quality observability",
            "quality ux", "quality documentation", "lifecycle compatibility",
            "lifecycle release", "lifecycle dependencies", "manage bootstrap",
            "manage adopt", "manage sync", "manage guidance", "manage issue inspect/archive/restore", "manage reference", "evaluate agent",
        ):
            with self.subTest(command=command):
                self.assertIn(f"`{command}`", router)
        for contract in (
            "Natural-language", "unknown", "ambiguous", "Risk-proportional",
            "module selection never expands permission", "not an operating-system command",
        ):
            self.assertIn(contract.lower(), (router + skill).lower())

    def test_optional_lifecycle_workflows_are_not_standard_quality_gates(self) -> None:
        orchestration = module("development", "devconcord-development-orchestration").read_text(
            encoding="utf-8"
        )
        unified = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in (
            "not standard-loop steps", "not a gate", "do not stop unrelated work",
            "does not authorize an automatic handoff",
        ):
            self.assertIn(phrase, orchestration.lower())
        for name in (
            "devconcord-compatibility-migration",
            "devconcord-release-engineering",
            "devconcord-dependency-governance",
        ):
            self.assertIn(name, unified)
        self.assertIn("workflows are optional", unified.lower())

    def test_decision_resolution_contract_keeps_records_authority_and_issue_state_distinct(self) -> None:
        decision = module("development", "devconcord-decision-resolution")
        module_text = decision.read_text(encoding="utf-8")
        workflow_text = (decision.parent / "references" / "workflow.md").read_text(encoding="utf-8")
        issue_guide = (ROOT / "docs" / "work-management" / "issue-tracking.md").read_text(
            encoding="utf-8"
        )
        issue_template = (ROOT / "docs" / "work-management" / "templates" / "issue-register.md").read_text(
            encoding="utf-8"
        )
        for state in ("未整理", "調査中", "判断可能", "承認待ち", "解決済み", "保留"):
            with self.subTest(state=state):
                self.assertIn(state, module_text + workflow_text + issue_guide)
        for contract in (
            "DEC-####", "not another decision record", "recommendation is not approval",
            "does not complete or automatically unblock", "Resolved", "Bypassed Safely",
            "Escalated", "reconsideration", "decision-changing evidence",
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract.lower(), (module_text + workflow_text).lower())
        self.assertIn("DEC-0001", issue_template)
        self.assertIn("書式例", issue_template)
        self.assertIn("実在の未決事項として登録しない", issue_template)
        self.assertIn("Related DEC ID", (ROOT / "docs" / "work-management" / "templates" / "handoff.md").read_text(
            encoding="utf-8"
        ))
        self.assertIn("Decision Resolution & Unblocking", issue_guide)

    def test_issue_record_updates_do_not_force_quality_rescoring_and_fixture_is_present(self) -> None:
        issue_guide = (ROOT / "docs" / "work-management" / "issue-tracking.md").read_text(
            encoding="utf-8"
        )
        update_section = issue_guide.split("## 5. 課題表の更新手順", maxsplit=1)[1].split(
            "## 6. ", maxsplit=1
        )[0]
        issue_module = module("development", "devconcord-issue-driven-development").read_text(
            encoding="utf-8"
        )
        self.assertIn("通常のIssue/DEC状態", update_section)
        self.assertIn("全10軸を再採点しない", update_section)
        self.assertIn("明示的な完成度監査・リリース判定", update_section)
        normalized_issue_module = " ".join(issue_module.lower().split())
        self.assertIn("do not change a completion score for routine work", normalized_issue_module)

        fixture = ROOT / "tests" / "integration" / "fixtures" / "decision-resolution"
        for relative in (
            "README.md", "docs/requirements.md", "docs/adr.md", "docs/issues.md",
            "docs/risks.md", "docs/handoff.md", "docs/parser.md", "src/exporter.py",
            "src/parser.py", "tests/test_exporter.py", "tests/test_parser.py",
        ):
            with self.subTest(fixture_file=relative):
                self.assertTrue((fixture / relative).is_file())
        issues = (fixture / "docs" / "issues.md").read_text(encoding="utf-8")
        self.assertIn("DEC-1001", issues)
        self.assertIn("ISS-1003", issues)
        self.assertIn("Product owner", issues)

    def test_federated_issue_register_and_optional_tags_contract(self) -> None:
        work_management = ROOT / "docs" / "work-management"
        guide = (work_management / "issue-tracking.md").read_text(encoding="utf-8")
        single = (work_management / "templates" / "issue-register.md").read_text(
            encoding="utf-8"
        )
        main = (work_management / "templates" / "issue-register-main.md").read_text(
            encoding="utf-8"
        )
        subregister = (
            work_management / "templates" / "issue-register-subregister.md"
        ).read_text(encoding="utf-8")
        issue_workflow = (
            MODULES / "development" / "devconcord-issue-driven-development"
            / "references" / "workflow.md"
        ).read_text(encoding="utf-8")
        issue_module = (
            MODULES / "development" / "devconcord-issue-driven-development" / "module.md"
        ).read_text(encoding="utf-8")
        orchestration = (
            MODULES / "development" / "devconcord-development-orchestration"
            / "references" / "workflow.md"
        ).read_text(encoding="utf-8")
        review = (
            MODULES / "verification" / "devconcord-repository-review" / "module.md"
        ).read_text(encoding="utf-8")
        gap = (
            MODULES / "verification" / "devconcord-gap-analysis" / "module.md"
        ).read_text(encoding="utf-8")
        integration = (ROOT / "tests" / "integration" / "README.md").read_text(
            encoding="utf-8"
        )

        for contract in (
            "単一課題表",
            "連合課題表",
            "唯一の正本",
            "ISS-####",
            "9999を超えたら5桁以上",
            "採番状態",
            "作業種別",
            "課題数を目標にしない",
            "要求整理",
            "ファイル",
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, guide)
        for tag in (
            "ARCH", "CORE", "QA", "OPS", "DOC", "SEC", "PERF", "UX", "REL",
            "IDEA", "REQ", "ENH",
        ):
            with self.subTest(tag=tag):
                self.assertIn(f"| {tag} |", guide)
        self.assertIn("優先度", guide)
        self.assertIn("完成度10軸", guide)
        self.assertIn("priority", issue_workflow.lower())
        for phrase in (
            "a code change is not a default requirement",
            "design, research, documentation",
            "Batch may include different work types",
        ):
            with self.subTest(issue_workflow=phrase):
                self.assertIn(phrase.lower(), " ".join(issue_workflow.lower().split()))
        self.assertIn("Tests and compiler checks apply", issue_module)
        self.assertIn("ten-axis", orchestration.lower())
        self.assertIn("A work unit may produce design, research, documentation", orchestration)
        for phrase in (
            "任意",
            "タグなし",
            "大文字小文字",
            "順序に意味を持たない集合",
            "完全一致",
            "すべて含む",
            "別名",
        ):
            with self.subTest(tag_contract=phrase):
                self.assertIn(phrase, guide)
        self.assertIn("ISS-####", main)
        self.assertIn("個々の課題状態・詳細・履歴・検証証拠を複製しません", main)
        self.assertIn("唯一の正本", subregister)
        self.assertIn("タグ（任意）", single)
        self.assertIn("タグ（任意）", subregister)
        self.assertIn("every requested tag", issue_workflow.lower())
        self.assertIn("main index", issue_workflow.lower())
        self.assertIn("optional tags", orchestration.lower())
        self.assertIn("optional tags can narrow", review.lower())
        self.assertIn("optional tags may narrow", gap.lower())
        self.assertIn("Federated Issue Register and Multi-Tag", integration)
        for scenario in (
            "設計書のみ", "技術調査のみ", "ドキュメント整理のみ",
            "ディレクトリ整理", "リファクタリング", "異種Batch",
            "重複ISS", "採番衝突", "索引切れ", "孤立課題表", "Branch統合",
        ):
            with self.subTest(issue_scenario=scenario):
                self.assertIn(scenario, integration)
        for phrase in (
            "大文字小文字を正規化", "両方を持つ", "ISS ID、優先度、状態",
            "10軸", "実エージェント", "未検証",
        ):
            with self.subTest(integration_contract=phrase):
                self.assertIn(phrase, integration)

        fixture_root = (
            ROOT / "tests" / "integration" / "fixtures" / "federated-issue-registers"
        )
        main_index = (fixture_root / "docs" / "ISSUES.md").read_text(encoding="utf-8")
        self.assertIn("issues/architecture.md", main_index)
        self.assertIn("issues/quality.md", main_index)
        records: list[tuple[str, set[str], str, Path]] = []
        for register in (fixture_root / "docs" / "issues").glob("*.md"):
            for line in register.read_text(encoding="utf-8").splitlines():
                if not line.startswith("| ISS-"):
                    continue
                columns = [column.strip() for column in line.strip("|").split("|")]
                issue_id, raw_tags = columns[0], columns[1]
                records.append((issue_id, {
                    tag.strip().upper()
                    for tag in raw_tags.split(",")
                    if tag.strip() != "—"
                }, columns[3], register))
        by_id: dict[str, list[Path]] = {}
        for issue_id, _tags, _status, path in records:
            by_id.setdefault(issue_id, []).append(path)
        self.assertTrue(all(len(paths) == 1 for paths in by_id.values()))
        for requested, expected in (
            ({"ARCH", "REL"}, {"ISS-0125"}),
            ({"SEC", "QA"}, {"ISS-0129"}),
            ({"QA", "OPS"}, {"ISS-0127"}),
            ({tag.upper() for tag in ("rel", "ARCH", "ARCH")}, {"ISS-0125"}),
        ):
            matching = {issue_id for issue_id, tags, _status, _path in records if requested <= tags}
            self.assertEqual(matching, expected)
        untagged = [record for record in records if record[0] == "ISS-0130"]
        self.assertEqual(len(untagged), 1)
        self.assertEqual(untagged[0][1], set())
        self.assertEqual(untagged[0][2], "Open")

    def test_optional_proposal_management_contract(self) -> None:
        work_management = ROOT / "docs" / "work-management"
        guide = (work_management / "issue-tracking.md").read_text(encoding="utf-8")
        single = (work_management / "templates" / "issue-register.md").read_text(
            encoding="utf-8"
        )
        subregister = (
            work_management / "templates" / "issue-register-subregister.md"
        ).read_text(encoding="utf-8")
        issue_module = (
            MODULES / "development" / "devconcord-issue-driven-development"
            / "module.md"
        ).read_text(encoding="utf-8")
        issue_workflow = (
            MODULES / "development" / "devconcord-issue-driven-development"
            / "references" / "workflow.md"
        ).read_text(encoding="utf-8")
        routing = (
            ROOT / ".agents" / "skills" / "devconcord" / "references" / "routing.md"
        ).read_text(encoding="utf-8")

        proposal_rules = guide.split("### 4.14 要望・提案・アイデア", 1)[1].split(
            "## 5. 課題表の更新手順", 1
        )[0]
        for phrase in (
            "既存ISSの必須カラム・ID・状態・履歴・完了条件・根拠",
            "優先度変更、Batchへの追加、採用、実装を許可しない",
            "提案の採否 `未判断 / 採用 / 保留 / 不採用` はISSの作業状態",
            "採否状態・タグ・優先度だけでは着手可否や実装候補を自動決定しない",
            "ユーザーが提案の評価だけを依頼した場合",
            "提案ISSから実装ISSへ、実装ISSから提案元へ相互参照を記録する",
            "未採用・保留・不採用の提案数や、採用率・実装数を完成度の評価軸にしない",
        ):
            with self.subTest(proposal_contract=phrase):
                self.assertIn(phrase, proposal_rules)
        main = (work_management / "templates" / "issue-register-main.md").read_text(
            encoding="utf-8"
        )
        for doc in (single, subregister):
            with self.subTest(template=doc[:40]):
                self.assertIn("課題管理規約 §4.14", doc)
                self.assertIn("Proposalの記録例（任意）", doc)
        for template in (single, main):
            for tag in ("IDEA", "REQ", "ENH"):
                with self.subTest(template=template[:30], tag=tag):
                    self.assertIn(f"| {tag} |", template)
        self.assertIn("§4.14", issue_module)
        self.assertIn("§4.14", issue_workflow)
        orchestration = (
            MODULES / "development" / "devconcord-development-orchestration"
            / "references" / "workflow.md"
        ).read_text(encoding="utf-8")
        implementation_planning = (
            MODULES / "development" / "devconcord-implementation-planning"
            / "module.md"
        ).read_text(encoding="utf-8")
        self.assertIn("status, tag, or priority alone", " ".join(orchestration.lower().split()))
        self.assertIn("§4.14", implementation_planning)
        self.assertIn("Assess this feature idea", routing)
        self.assertIn("design explore", routing)
        self.assertIn("implement authorized feature work in iss-####", routing.lower())
        self.assertIn("linked from accepted proposal iss-####", routing.lower())
        self.assertIn("Proposalの記録例（任意）", single)
        self.assertIn("Proposalの記録例（任意）", subregister)

    def test_proactive_product_evolution_routes_to_distinct_canonical_records(self):
        work = ROOT / "docs" / "work-management"
        guide = (work / "issue-tracking.md").read_text(encoding="utf-8")
        capture, evolution = guide.split("### 4.15 プロダクト進化候補表", 1)
        for phrase in (
            "| 改善 |",
            "| 進化 |",
            "作業用課題表の `ISS-####`",
            "進化候補表の `EVOL-####`",
            "必ず該当する正本に記録する",
            "新規採番せず",
            "読み取り専用・更新権限なし",
        ):
            with self.subTest(capture=phrase):
                self.assertIn(phrase, capture)
        for phrase in ("独立ファイル `EVOLUTION.md`", "ISS行やDEC節に混ぜない",
                       "通常の着手候補に入れない", "相互リンク"):
            with self.subTest(evolution=phrase):
                self.assertIn(phrase, evolution.split("## 5.", 1)[0])
        templates = work / "templates"
        for name in ("issue-register.md", "issue-register-main.md"):
            self.assertIn(
                "[進化候補表](EVOLUTION.md)",
                (templates / name).read_text(encoding="utf-8").split(
                    "## プロジェクト完成度評価", 1
                )[0],
            )
        template = (templates / "EVOLUTION.md").read_text(encoding="utf-8")
        self.assertIn("| ID | 提案 | 対象者・期待価値 |", template)
        self.assertIn("| 採否 | 関連ISS |", template)
        self.assertNotIn("| 進捗 |", template)

        package = ROOT / ".agents" / "skills" / "devconcord"
        skill = (package / "SKILL.md").read_text(encoding="utf-8")
        contracts = (package / "references" / "shared-contracts.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("shared-contracts.md#proactive-product-evolution", skill)
        self.assertIn("Read-only or unauthorized work reports candidates", contracts)
        self.assertIn("an addition to\n  Single/Batch/Iterate scope", contracts)

    def test_configuration_by_design_links_storage_search_and_verification(self) -> None:
        docs = ROOT / "docs"
        design = docs / "application-design"
        guide = (design / "configuration-by-design.md").read_text(encoding="utf-8")
        general = (docs / "common" / "ai-assisted-development.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("### 9.8 Configuration by Design", general)
        self.assertIn("configuration-by-design.md", general)
        for concept in (
            "アプリケーションコードの型付き設定定義をアプリ既定値の正本",
            "設定ファイルまたは設定DBから明示的な上書き値",
            "選んだスコープの上書きを削除する",
            "既定値と同じ値の明示保存とリセットを区別",
            "利用者の明示的な上書きを維持",
            "### 2.1 サーバー設定とユーザー設定を分ける",
            "サーバーがAPIや実処理で強制します",
            "個人設定のリセットはサーバー設定・他の利用者・他のスコープを変更しません",
            "GUIのないCLI・サーバーに画面を新設させません",
        ):
            with self.subTest(storage=concept):
                self.assertIn(concept, guide)
        ui = (design / "ui-ux-guide.md").read_text(encoding="utf-8").split(
            "### 12.4 設定検索と変更", 1
        )[1].split("## 13.", 1)[0]
        for concept in ("同義語・旧名称", "対象項目に直接移動", "項目単位のリセット",
                        "キーボード", "権限外の項目や秘密値"):
            with self.subTest(settings_search=concept):
                self.assertIn(concept, ui)
        contracts = (PACKAGE / "references" / "shared-contracts.md").read_text(
            encoding="utf-8"
        )
        workflow = module("design", "devconcord-ux-functional-design").read_text(
            encoding="utf-8"
        )
        self.assertIn("### Configuration by Design", contracts)
        self.assertIn("configuration file or database", contracts)
        self.assertIn("discover → navigate → change → reset", workflow)

    def test_managed_preferences_separate_resolution_permissions_and_storage(self) -> None:
        guide = (ROOT / "docs" / "application-design" / "configuration-by-design.md")
        policy = guide.read_text(encoding="utf-8").split(
            "### 2.2 ユーザー設定へのサーバー管理ポリシー", 1
        )[1].split("## 3.", 1)[0]
        for clause in (
            "強制値 → 有効な個人設定 → 組織の既定値 → アプリ既定値",
            "編集可否はこの順序とは別に判定",
            "編集不可にしただけでは、保存済みの値も実効値も置き換えない",
            "解除後は現在の制約で再検証し、有効なら復元する",
            "範囲外になった個人値を無断で切り詰めたり消したりしない",
            "直前の有効なポリシーを保つ",
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, policy)
        contracts = (PACKAGE / "references" / "shared-contracts.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("Apply permission independently", contracts)

    def test_evolution_intake_routes_and_separates_decision_authority(self) -> None:
        router = (PACKAGE / "references" / "routing.md").read_text(encoding="utf-8")
        intake = module("development", "devconcord-evolution-intake").read_text(
            encoding="utf-8"
        )
        for operation in ("scan", "evaluate", "recommend", "resolve", "auto-intake"):
            with self.subTest(operation=operation):
                command = f"| `evolution {operation}` |"
                self.assertIn(
                    f"{command} `development/devconcord-evolution-intake` |",
                    router,
                )
                row = next(line for line in intake.splitlines() if line.startswith(command))
                if operation in {"scan", "evaluate", "recommend"}:
                    self.assertIn("Read-only", row)
                elif operation == "resolve":
                    self.assertIn("specific user's authorized", row)
                else:
                    self.assertIn("never rejects", row)
                    self.assertIn("Explicit auto-intake delegation", row)

        normalized = " ".join(intake.split())
        for contract in (
            "hold, never reject",
            "Do not overwrite a human hold, human rejection, existing adoption",
            "out-of-scope, unevaluated, or over-budget",
            "A default automatic intake creates or links an evaluation ISS",
            "A hold or rejection creates no new ISS",
            "The ISS links back to the EVOL ID",
            "If interrupted, inspect both sides before retrying",
            "or authorizes execution",
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, normalized)

    def test_agent_evaluation_separates_routing_and_specialist_use_effects(self) -> None:
        evaluation = (ROOT / "tests/integration/README.md").read_text(encoding="utf-8")
        self.assertIn("Natural-language routing before/after evaluation", evaluation)
        self.assertIn("Decision Resolution workflow-use evaluation", evaluation)
        self.assertIn("not evidence that natural-language routing improved", evaluation)
        self.assertIn("Developer effort and cognitive-load observations", evaluation)
        self.assertIn("report cognitive-load improvement as unmeasured", evaluation)
        self.assertIn("Explicit workflow selection and clarification", evaluation)
        for scenario in (
            "A. Natural-language routing before/after evaluation",
            "B. Decision Resolution workflow-use evaluation",
            "Checkpoint and resume run",
            "C. HANDOFF",
            "D. Scope",
            "E. Installed Reference",
        ):
            with self.subTest(scenario=scenario):
                self.assertIn(scenario, evaluation)
        behavior_module = " ".join(
            (MODULES / "evaluation" / "devconcord-agent-behavior-evaluation" / "module.md")
            .read_text(encoding="utf-8")
            .split()
        )
        self.assertIn("separate same-prompt revision comparisons", behavior_module)
        self.assertIn("effort proxies", behavior_module)
        self.assertIn("cognitive-load effects as unmeasured", behavior_module)

    def test_development_handoff_is_optional_evidence_context_not_a_parallel_ledger(self) -> None:
        template = ROOT / "docs" / "work-management" / "templates" / "handoff.md"
        issue_guide = (ROOT / "docs" / "work-management" / "issue-tracking.md").read_text(
            encoding="utf-8"
        )
        common = (ROOT / "docs" / "common" / "ai-assisted-development.md").read_text(
            encoding="utf-8"
        )
        issue_module = module("development", "devconcord-issue-driven-development").read_text(
            encoding="utf-8"
        )
        issue_workflow = (
            module("development", "devconcord-issue-driven-development").parent
            / "references" / "workflow.md"
        ).read_text(encoding="utf-8")
        orchestration = module("development", "devconcord-development-orchestration").read_text(
            encoding="utf-8"
        )
        orchestration_workflow = (
            module("development", "devconcord-development-orchestration").parent
            / "references" / "workflow.md"
        ).read_text(encoding="utf-8")
        template_text = template.read_text(encoding="utf-8")
        agents_guidance = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        review_guidance = (ROOT / "REVIEW.md").read_text(encoding="utf-8")
        guidance_generation = (
            MODULES / "management" / "devconcord-generate-agent-guidance"
            / "references" / "agents-md.md"
        ).read_text(encoding="utf-8")
        checklist_heading = issue_guide.index("## 7. 運用チェックリスト")
        handoff_heading = issue_guide.index("## 8. 開発引継ぎ（HANDOFF.md）")
        checklist_item = issue_guide.index("- [ ] 冒頭の完成度評価")

        for section in (
            "Baseline", "Current Focus", "Verified Progress", "Pending Verification",
            "Important Findings", "Blockers / Approval Boundaries", "Next Safe Actions",
            "Stop Conditions",
        ):
            with self.subTest(template_section=section):
                self.assertIn(f"## {section}", template_text)
        for phrase in (
            "唯一の正本", "複製しません", "再開時", "競合", "権限", "更新",
        ):
            with self.subTest(issue_contract=phrase):
                self.assertIn(phrase, issue_guide)
        self.assertLess(checklist_heading, checklist_item)
        self.assertLess(checklist_item, handoff_heading)
        for phrase in (
            "optional", "not a required loop artifact", "quality gate",
            "finite budget", "evidence freshness", "current user's",
        ):
            with self.subTest(orchestration_contract=phrase):
                self.assertIn(phrase.lower(), (common + orchestration + orchestration_workflow).lower())
        self.assertIn("Plan mode", (issue_module + issue_workflow))
        self.assertIn("never modify", issue_workflow)
        self.assertIn("concurrent edits", orchestration_workflow)
        self.assertIn("not overwrite", orchestration_workflow)
        self.assertIn("HANDOFF", agents_guidance)
        self.assertIn("検証", agents_guidance)
        self.assertIn("同じディレクトリ", template_text)
        self.assertIn("beside the target's authoritative", issue_module.lower())
        self.assertIn("same directory as the", orchestration_workflow.lower())
        self.assertIn("課題表と同じディレクトリ", issue_guide)
        self.assertIn("課題表と同じディレクトリ", guidance_generation)
        self.assertIn("課題表と同じディレクトリ", review_guidance)

    def test_module_contracts_and_supporting_references_are_retained(self) -> None:
        contracts = {
            ("quality", "devconcord-design-security"): ("trust boundary", "長期秘密"),
            ("design", "devconcord-ux-functional-design"): ("user task", "acceptance"),
            ("development", "devconcord-issue-driven-development"): ("issue register", "verification"),
            ("verification", "devconcord-repository-review"): ("evidence", "severity"),
            ("lifecycle", "devconcord-compatibility-migration"): ("compatibility risk", "rollback"),
            ("management", "devconcord-sync-guidance"): ("baseline", "local edits"),
            ("evaluation", "devconcord-agent-behavior-evaluation"): ("discovery", "execution"),
        }
        for (category, name), phrases in contracts.items():
            text = module(category, name).read_text(encoding="utf-8").lower()
            for phrase in phrases:
                with self.subTest(module=name, phrase=phrase):
                    self.assertIn(phrase, text)
        for path in MODULES.rglob("*.md"):
            if path.name == "module.md":
                continue
            self.assertTrue(path.is_file())

    def test_specialized_workflow_authority_and_evidence_contracts(self) -> None:
        contracts = {
            ("design", "devconcord-design-orchestration"): (
                "explore", "do not edit", "explicit approval", "stop when",
            ),
            ("development", "devconcord-development-orchestration"): (
                "plan", "iterate", "stabilize", "budget", "quality gates", "stop",
            ),
            ("development", "devconcord-issue-driven-development"): (
                "issue register", "priority", "dependencies", "completion", "evidence",
            ),
            ("verification", "devconcord-test-design"): (
                "independent", "oracle", "acceptance", "executed test", "risk",
            ),
            ("verification", "devconcord-repository-review"): (
                "read-only", "evidence", "severity", "regression", "unverified",
            ),
            ("verification", "devconcord-root-cause-analysis"): (
                "symptom", "falsifiable", "hypothesis", "diagnostic", "repair",
            ),
            ("quality", "devconcord-design-security"): (
                "trust boundary", "asset", "threat", "invariant", "verification",
            ),
            ("quality", "devconcord-design-robustness"): (
                "failure", "concurrency", "cancellation", "recovery", "invariant",
            ),
            ("management", "devconcord-bootstrap-from-design"): (
                "source", "provenance", "existing", "do not invent",
            ),
            ("management", "devconcord-adopt-guidance"): (
                "source", "preserve", "provenance", "do not imply",
            ),
            ("management", "devconcord-sync-guidance"): (
                "baseline", "local edits", "do not overwrite", "same commit",
            ),
            ("management", "devconcord-generate-agent-guidance"): (
                "review.md", "agents.md", "availability", "never install",
            ),
            ("lifecycle", "devconcord-compatibility-migration"): (
                "compatibility risk", "migration", "rollback", "irreversible",
            ),
            ("lifecycle", "devconcord-release-engineering"): (
                "explicitly authorized", "rollback", "candidate", "never publish",
            ),
            ("lifecycle", "devconcord-dependency-governance"): (
                "update", "license", "supply-chain", "optional",
            ),
        }
        for (category, name), phrases in contracts.items():
            entry = module(category, name)
            text = "\n".join(
                path.read_text(encoding="utf-8")
                for path in sorted(entry.parent.rglob("*.md"))
            ).lower()
            for phrase in phrases:
                with self.subTest(module=name, phrase=phrase):
                    self.assertIn(phrase.lower(), text)

        orchestration = module("development", "devconcord-development-orchestration").read_text(
            encoding="utf-8"
        ).lower()
        for phrase in (
            "not standard-loop steps", "not a gate", "do not stop unrelated work",
            "non-use as a defect", "does not authorize an automatic handoff",
        ):
            self.assertIn(phrase, orchestration)

    def test_official_name_rule_does_not_apply_to_external_skill_validation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "vendor-example"
            skill.mkdir()
            (skill / "SKILL.md").write_text(
                "---\nname: vendor-example\ndescription: External test skill.\n---\n\nBody.\n",
                encoding="utf-8",
            )
            from scripts.agent_skills import validate_skill_directory

            self.assertEqual(validate_skill_directory(skill), [])
            self.assertEqual(validate_skill_roots([root]), [])
            self.assertTrue(validate_official_skill_names(root))

    def test_duplicate_fingerprints_match_management_hash_and_ignore_empty_directories(self) -> None:
        from scripts.manage_skills import _portable_tree_digest

        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            first_root = project / ".agents" / "skills"
            second_root = project / ".claude" / "skills"
            first = first_root / "vendor-example"
            second = second_root / "vendor-example"
            first.mkdir(parents=True)
            second.mkdir(parents=True)
            content = (
                "---\nname: vendor-example\ndescription: Example external workflow.\n---\n\nBody.\n"
            )
            for skill in (first, second):
                (skill / "SKILL.md").write_text(content, encoding="utf-8")
                (skill / "references").mkdir()
                (skill / "references" / "details.md").write_text("Details.\n", encoding="utf-8")
                localized = skill / "references" / "詳細"
                localized.mkdir()
                (localized / "guide.md").write_text("Localized path.\n", encoding="utf-8")
                executable = skill / "bin" / "tool"
                executable.parent.mkdir()
                executable.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            (second / "empty" / "nested").mkdir(parents=True)

            executable_files = ("bin/tool",)
            first_digest = _portable_skill_fingerprint(first, executable_files)
            second_digest = _portable_skill_fingerprint(second, executable_files)
            self.assertEqual(first_digest, second_digest)
            self.assertEqual(first_digest, _portable_tree_digest(first, executable_files))
            self.assertEqual(second_digest, _portable_tree_digest(second, executable_files))
            self.assertEqual(
                validate_skill_roots(
                    [first_root, second_root],
                    duplicate_allowances={
                        ("vendor-example", (".agents/skills", ".claude/skills"))
                    },
                ),
                [],
            )

    def test_docs_and_cli_refer_to_the_unified_package(self) -> None:
        guide = (ROOT / "docs" / "agent-skills.md").read_text(encoding="utf-8")
        source_index = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
        cli = (ROOT / "scripts" / "manage_skills.py").read_text(encoding="utf-8")
        self.assertIn("--skill devconcord", guide)
        public_skill = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")
        reference_module = module("management", "devconcord-reference").read_text(encoding="utf-8")
        self.assertIn("/configured/source_root/scripts/manage_skills.py", public_skill)
        self.assertIn("current project working directory does not need to contain DevConcord", public_skill)
        self.assertIn("/configured/source_root/scripts/manage_skills.py", reference_module)
        self.assertIn("`--summary`", guide)
        self.assertIn("--summary", cli)
        self.assertIn("migrate --scope user", guide)
        self.assertIn("--apply", guide)
        self.assertNotRegex(guide, r"(?m)^\s+--skills\s+devconcord-")
        self.assertIn("Unified Skill", source_index)
        self.assertIn("--skills selection is retired", cli)


if __name__ == "__main__":
    unittest.main()
