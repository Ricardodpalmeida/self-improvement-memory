"""Synthetic, stdlib-only regression cases; no real memory is read or written."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_sim", ROOT / "scripts/check_sim.py")
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="sim-test-", dir=ROOT / "tests")
        self.addCleanup(self.temporary.cleanup)
        self.memory = Path(self.temporary.name) / "sim"
        shutil.copytree(ROOT / "examples/sim", self.memory)
        self.note = self.memory / "P-001-search-provider-timeout.md"
        self.index = self.memory / "index.md"

    def change(self, path, old, new):
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def run_check(self, expected=0, contains=None):
        before = {p.name: p.read_bytes() for p in self.memory.iterdir() if p.is_file()}
        result = subprocess.run([sys.executable, str(ROOT / "scripts/check_sim.py"), str(self.memory)],
                                capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        if contains:
            self.assertIn(contains, result.stdout)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.memory.iterdir() if p.is_file()})
        return result.stdout

    def test_examples_are_read_only(self):
        self.run_check(contains="outcome pending")

    def test_missing_index_entry(self):
        self.index.write_text("\n".join(line for line in self.index.read_text().splitlines()
                                        if not line.startswith("| [P-001]")), encoding="utf-8")
        self.run_check(1, "no line in index.md")

    def test_duplicate_rows_even_if_identical(self):
        row = next(line for line in self.index.read_text().splitlines() if line.startswith("| [P-001]"))
        with self.index.open("a", encoding="utf-8") as handle:
            handle.write(row + "\n")
        self.run_check(1, "duplicate index row")

    def test_duplicate_note_ids(self):
        shutil.copyfile(self.note, self.memory / "P-001-copy.md")
        self.run_check(1, "also used by")

    def test_filename_id(self):
        self.change(self.note, "id: P-001", "id: P-099")
        self.run_check(1, "filename id")

    def test_invalid_status(self):
        self.change(self.note, "status: resolved", "status: done")
        self.run_check(1, "invalid status")

    def test_exact_frontmatter_boundary(self):
        self.change(self.note, "aliases: []\n---\n", "aliases: []\n---suffix\n")
        self.run_check(1, "frontmatter")

    def test_boundary_at_eof_and_crlf(self):
        self.assertEqual(checker.frontmatter("---\nid: P-001\n---")["id"], "P-001")
        self.assertEqual(checker.frontmatter("---\r\nid: P-001\r\n---\r\n")["id"], "P-001")

    def test_invalid_utf8(self):
        for path in (self.note, self.index):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                path.write_bytes(b"\xff")
                self.run_check(1, "cannot read")
                path.write_bytes(original)

    def test_unreadable_data_and_directory(self):
        for failure in ("index", "note", "directory"):
            with self.subTest(failure=failure):
                real_read = Path.read_text
                def read(path, *args, **kwargs):
                    if path == (self.index if failure == "index" else self.note):
                        raise PermissionError("synthetic denial")
                    return real_read(path, *args, **kwargs)
                output = io.StringIO()
                with contextlib.redirect_stdout(output), patch.object(Path, "read_text", read):
                    if failure == "directory":
                        with patch.object(Path, "iterdir", side_effect=PermissionError("synthetic denial")):
                            result = checker.main(["check_sim.py", str(self.memory)])
                    else:
                        result = checker.main(["check_sim.py", str(self.memory)])
                self.assertEqual(result, 1, output.getvalue())
                self.assertIn("cannot read", output.getvalue())

    def test_missing_and_pending_observed_never_resolve(self):
        original = self.note.read_text()
        for replacement in ("", "- **Observed:** pending\n", "- **Observed:**\n",
                            "- **Observed:** none\n", "- **Observed:** -\n"):
            with self.subTest(replacement=replacement):
                self.note.write_text(original, encoding="utf-8")
                line = next(line for line in original.splitlines(True) if line.startswith("- **Observed:**"))
                self.change(self.note, line, replacement)
                self.run_check(1, "resolved, but an attempt is still pending or open")

    def test_superseded_open_risk_remains_open(self):
        self.change(self.note, "- **Open:** none", "- **Open:** confirm real scheduled run")
        self.run_check(1, "resolved, but an attempt is still pending or open")

    def test_explicit_closed_disposition(self):
        self.change(self.note, "- **Open:** none", "- **Open:** none (superseded by next attempt; fixture evidence linked above)")
        self.run_check()

    def test_legacy_and_optional_auxiliary_fields(self):
        self.note.write_text("\n".join(line for line in self.note.read_text().splitlines()
                                     if not line.startswith(tuple("- **" + field + ":**" for field in
                                                                  ("Fixed", "Missed", "Open", "Links", "Backfilled")))) + "\n",
                             encoding="utf-8")
        self.run_check()

    def test_index_open_parity_both_directions(self):
        original = self.index.read_text()
        for old, new in (("next nightly job completes; regression checks pass", "none"),
                         ("| none |", "| another live check |")):
            with self.subTest(old=old):
                self.index.write_text(original, encoding="utf-8")
                self.change(self.index, old, new)
                self.run_check(1, "open predictions")

    def test_summary_paraphrase_is_allowed(self):
        self.change(self.index, "next nightly job completes; regression checks pass", "await overnight execution and tests")
        self.run_check()

    def test_existing_status_link_and_date_checks(self):
        original = self.index.read_text()
        for old, new, diagnostic in (
            ("| resolved |", "| open |", "index status"),
            ("P-001-search-provider-timeout.md", "P-001-missing.md", "index links"),
            ("| none | 2026-11-28 |", "| none | 2026-11-27 |", "index last attempt"),
        ):
            with self.subTest(diagnostic=diagnostic):
                self.index.write_text(original, encoding="utf-8")
                self.change(self.index, old, new)
                self.run_check(1, diagnostic)

    def test_parked_and_larger_ids(self):
        target = self.memory / "P-1001-search-provider-timeout.md"
        self.note.rename(target)
        self.change(target, "id: P-001", "id: P-1001")
        self.change(target, "status: resolved", "status: parked")
        self.change(self.index, "P-001", "P-1001")
        self.change(self.index, "| resolved |", "| parked |")
        self.run_check()

    def test_empty_index_predictions_rejected(self):
        self.change(self.index, "| none |", "|  |")
        self.run_check(1, "open predictions")

    def test_pending_without_open_field_still_needs_index_warning(self):
        note = self.memory / "P-002-nightly-job-after-upgrade.md"
        self.change(note, "- **Open:** next nightly job completes; regression checks pass\n", "")
        self.change(self.index, "next nightly job completes; regression checks pass", "none")
        self.run_check(1, "open predictions")

    def test_no_attempts_cannot_prove_resolution(self):
        self.note.write_text(self.note.read_text().split("## Attempt", 1)[0], encoding="utf-8")
        self.run_check(1, "resolved, but no attempts")

    def test_malformed_row(self):
        self.change(self.index, "| none | 2026-11-28 |", "| 2026-11-28 |")
        self.run_check(1, "expected 4 index cells")


if __name__ == "__main__":
    unittest.main()
