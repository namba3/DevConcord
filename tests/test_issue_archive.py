"""Issue archive CLI and validator regression tests."""
from __future__ import annotations

from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import tempfile
import unittest

from scripts import manage_issue_archive as archive
from scripts import validate_docs


ROW_HEADERS = "| ID | 分類 | タグ（任意） | 優先度 | 状態 | 課題・影響 | 完了条件 | 根拠・検証 | 完了日 |\n"
ROW_SEPARATOR = "|---|---|---|---|---|---|---|---|---|\n"
DONE = "| ISS-0001 | QA | — | P2 | 完了 | 既存問題 | 動作確認 | tests passed | 2026-01-01 |\n"
OPEN = "| ISS-0002 | QA | — | P3 | 未着手 | 次の問題 | tests | evidence | — |\n"


class IssueArchiveTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.active = self.root / "issues.md"
        self.archive = self.root / "issues/archive"
        self.active.write_text(
            "# Issue Register\n\n## 共通ISS採番\n\n- 次の未割当番号: ISS-0003\n\n"
            "## 課題一覧\n\n" + ROW_HEADERS + ROW_SEPARATOR + DONE + OPEN,
            encoding="utf-8",
        )

    def cli(self, *args):
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = archive.main(["--issue-register", str(self.active), "--archive-dir", str(self.archive), *args])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_inspect_and_dry_run_do_not_create_archive(self):
        original = self.active.read_bytes()
        self.assertEqual(self.cli("inspect")[0], 0)
        code, output, err = self.cli("archive", "--ids", "ISS-0001")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("dry-run", output)
        self.assertEqual(original, self.active.read_bytes())
        self.assertFalse(self.archive.exists())

    def test_archive_then_restore_one_canonical_record(self):
        code, output, err = self.cli("archive", "--ids", "ISS-0001", "--apply")
        self.assertEqual((code, err), (0, ""), err)
        year = __import__("datetime").date.today().year
        closed = self.archive / f"closed-{year}.md"
        self.assertTrue(closed.is_file())
        self.assertNotIn(DONE.strip(), self.active.read_text(encoding="utf-8"))
        self.assertIn(DONE.strip(), closed.read_text(encoding="utf-8"))
        self.assertEqual(validate_docs.validate_single_issue_register(self.active, self.archive), [])
        self.assertIn("ISS-0002", self.active.read_text(encoding="utf-8"))

        code, output, err = self.cli("restore", "--ids", "ISS-0001", "--reason", "completion was premature", "--apply")
        self.assertEqual((code, err), (0, ""), err)
        self.assertIn("ISS-0001 | QA | — | P2 | 未着手", self.active.read_text(encoding="utf-8"))
        self.assertIn("completion was premature", self.active.read_text(encoding="utf-8"))
        self.assertNotIn(DONE.strip(), closed.read_text(encoding="utf-8"))
        self.assertEqual(validate_docs.validate_single_issue_register(self.active, self.archive), [])

    def test_supported_id_header_aliases_archive_and_restore(self):
        # Same concept, different localized/legacy header: preserve the original schema.
        original = self.active.read_text(encoding="utf-8")
        for header in ("Issue ID", "課題ID", "課題番号", "課題ID番号"):
            with self.subTest(header=header), tempfile.TemporaryDirectory() as directory:
                self.active = Path(directory) / "issues.md"
                self.archive = Path(directory) / "archive"
                self.active.write_text(original.replace("| ID |", f"| {header} |"), encoding="utf-8")
                self.assertEqual(validate_docs.validate_single_issue_register(self.active), [])
                code, _, err = self.cli("archive", "--ids", "ISS-0001", "--apply")
                self.assertEqual(code, 0, err)
                archived = next(self.archive.glob("closed-*.md"))
                self.assertIn(f"| {header} |", archived.read_text(encoding="utf-8"))
                code, _, err = self.cli("restore", "--ids", "ISS-0001", "--reason", "reopen", "--apply")
                self.assertEqual(code, 0, err)
                self.assertIn(f"| {header} |", self.active.read_text(encoding="utf-8"))
                self.assertEqual(validate_docs.validate_single_issue_register(self.active, self.archive), [])

    def test_terminal_vocabulary_is_not_decision_or_requirement_state(self):
        self.assertEqual(archive.TERMINAL, validate_docs.ARCHIVE_TERMINAL)
        self.assertEqual(archive.STATUS_HEADERS, validate_docs.STATUS_HEADERS)
        original = self.active.read_text(encoding="utf-8")
        for status in ("解決済み", "検証済み", "採用"):
            with self.subTest(status=status):
                self.active.write_text(original.replace("| 完了 |", f"| {status} |"), encoding="utf-8")
                before = self.active.read_bytes()
                code, _, _ = self.cli("archive", "--ids", "ISS-0001", "--apply")
                self.assertEqual(code, 1)
                self.assertEqual(self.active.read_bytes(), before)
                self.assertFalse(self.archive.exists())

    def test_restore_requires_a_reason(self):
        self.assertEqual(self.cli("archive", "--ids", "ISS-0001", "--apply")[0], 0)
        self.assertEqual(self.cli("restore", "--ids", "ISS-0001", "--apply")[0], 1)

    def test_crlf_is_preserved_across_archive_and_restore(self):
        # Simulate a Windows checkout even on Linux runners.
        before = self.active.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        self.active.write_bytes(before)
        self.assertEqual(self.cli("archive", "--ids", "ISS-0001", "--apply")[0], 0)
        archived = self.active.read_bytes()
        self.assertIn(b"\r\n", archived)
        self.assertNotIn(b"\n", archived.replace(b"\r\n", b""))
        code, _, err = self.cli("restore", "--ids", "ISS-0001", "--reason", "Premature closure", "--apply")
        self.assertEqual(code, 0, err)
        restored = self.active.read_bytes()
        self.assertIn(b"\r\n", restored)
        self.assertNotIn(b"\n", restored.replace(b"\r\n", b""))
        self.assertEqual(validate_docs.validate_single_issue_register(self.active, self.archive), [])

    def test_post_apply_validation_failure_rolls_back(self):
        original = self.active.read_bytes()
        with patch.object(archive, "_validate", side_effect=[None, archive.ArchiveError("injected postcheck")]):
            code, _, err = self.cli("archive", "--ids", "ISS-0001", "--apply")
        self.assertEqual(code, 1)
        self.assertIn("original files restored", err)
        self.assertEqual(self.active.read_bytes(), original)
        self.assertEqual(list(self.archive.glob("*.md")), [])

    def test_missing_evidence_is_not_archived(self):
        self.active.write_text(self.active.read_text(encoding="utf-8").replace("tests passed", "—"), encoding="utf-8")
        code, _, err = self.cli("archive", "--ids", "ISS-0001", "--apply")
        self.assertEqual(code, 1)
        self.assertIn("completion criteria and evidence", err)
        self.assertFalse(self.archive.exists())

    def test_duplicate_active_archive_id_is_rejected(self):
        self.archive.mkdir(parents=True)
        old = self.active.read_text(encoding="utf-8")
        self.active.write_text(old + "\n## 完了課題アーカイブ\n- [closed](issues/archive/closed-2026.md)\n", encoding="utf-8")
        (self.archive / "closed-2026.md").write_text(
            "# Archive\n\n## ISS-0001\n\n" + ROW_HEADERS + ROW_SEPARATOR + DONE, encoding="utf-8"
        )
        errors = validate_docs.validate_single_issue_register(self.active, self.archive)
        self.assertTrue(any("duplicate issue ID" in e for e in errors), errors)
        self.assertEqual(self.cli("inspect")[0], 1)

    def test_unindexed_archive_rejected(self):
        self.archive.mkdir(parents=True)
        (self.archive / "closed-2026.md").write_text("# Archive\n", encoding="utf-8")
        errors = validate_docs.validate_single_issue_register(self.active, self.archive)
        self.assertTrue(any("unindexed archive" in e for e in errors), errors)

    def test_nonterminal_and_detail_require_manual_review(self):
        code, _, err = self.cli("archive", "--ids", "ISS-0002")
        self.assertEqual(code, 1)
        self.assertIn("terminal status", err)
        self.active.write_text(self.active.read_text(encoding="utf-8") + "\n### ISS-0001 details\nhistory\n", encoding="utf-8")
        code, _, err = self.cli("archive", "--ids", "ISS-0001")
        self.assertEqual(code, 1)
        self.assertIn("detailed heading", err)

    def test_linked_issue_requires_manual_review(self):
        original = self.active.read_text(encoding="utf-8")
        self.active.write_text(original + "\nSee [ISS-0001](issues.md) for the prior verification.\n", encoding="utf-8")
        code, _, err = self.cli("archive", "--ids", "ISS-0001", "--apply")
        self.assertEqual(code, 1)
        self.assertIn("linked ISS reference", err)
        self.assertFalse(self.archive.exists())

    def test_auto_skips_insufficient_eligible_candidates(self):
        code, output, _ = self.cli("archive", "--auto")
        self.assertEqual(code, 0)
        self.assertIn("no batch", output)
        self.assertFalse(self.archive.exists())
        code, output, _ = self.cli("archive", "--auto", "--min-closed-count", "1")
        self.assertEqual(code, 0)
        self.assertIn("dry-run", output)

    def test_fenced_index_example_does_not_count_as_live_archive(self):
        self.active.write_text(
            self.active.read_text(encoding="utf-8") +
            "\n## 完了課題アーカイブ\n\n" +
            "```markdown\n- [example](issues/archive/closed-2026.md)\n```\n",
            encoding="utf-8",
        )
        code, _, error = self.cli("inspect")
        self.assertEqual(code, 0, error)
        code, _, error = self.cli("archive", "--ids", "ISS-0001", "--apply")
        self.assertEqual(code, 0, error)
        self.assertEqual(validate_docs.validate_single_issue_register(self.active, self.archive), [])
        index = self.active.read_text(encoding="utf-8")
        self.assertIn("- [終端ISS closed-", index)

    def test_archive_link_requires_explicit_scope(self):
        self.active.write_text(self.active.read_text(encoding="utf-8") + "\n## 完了課題アーカイブ\n- [missing](issues/archive/closed-2026.md)\n", encoding="utf-8")
        errors = validate_docs.validate_single_issue_register(self.active)
        self.assertTrue(any("require explicit --archive-dir" in e for e in errors), errors)

    def test_federated_archive_with_nested_managed_directory(self):
        main = self.root / "ISSUES.md"
        managed = self.root / "issues"
        managed.mkdir(exist_ok=True)
        sub = managed / "quality.md"
        sub.write_text("# Quality\n\n## 課題一覧\n" + ROW_HEADERS + ROW_SEPARATOR + DONE, encoding="utf-8")
        main.write_text(
            "# Main\n\n## 共通ISS採番\n- 次の未割当番号: ISS-0003\n\n"
            "## サブ課題表\n- [Quality](issues/quality.md)\n", encoding="utf-8"
        )
        self.assertEqual(validate_docs.validate_federated_issue_register(main, managed), [])
        stdout, stderr = StringIO(), StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = archive.main([
                "archive", "--issue-main", str(main), "--managed-dir", str(managed),
                "--archive-dir", str(managed / "archive"), "--ids", "ISS-0001", "--apply"
            ])
        self.assertEqual(code, 0, stderr.getvalue())
        self.assertEqual(validate_docs.validate_federated_issue_register(main, managed, managed / "archive"), [])
        self.assertNotIn(DONE.strip(), sub.read_text(encoding="utf-8"))

    def test_archive_status_and_counter_are_validated(self):
        self.archive.mkdir(parents=True)
        self.active.write_text(self.active.read_text(encoding="utf-8") + "\n## 完了課題アーカイブ\n- [closed](issues/archive/closed-2026.md)\n", encoding="utf-8")
        (self.archive / "closed-2026.md").write_text(
            "# Archive\n\n## 共通ISS採番\n- 次の未割当番号: ISS-9999\n\n"
            + ROW_HEADERS + ROW_SEPARATOR + OPEN.replace("ISS-0002", "ISS-0008"), encoding="utf-8"
        )
        errors = validate_docs.validate_single_issue_register(self.active, self.archive)
        self.assertTrue(any("terminal status" in e for e in errors), errors)
        self.assertTrue(any("second ISS counter" in e for e in errors), errors)
        self.assertTrue(any("next ISS counter" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
