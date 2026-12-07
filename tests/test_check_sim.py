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
        self.change(self.note, "\n---\n\nThis", "\n---suffix\n\nThis")
        self.run_check(1, "frontmatter")

    def test_note_without_search_aliases(self):
        original = self.note.read_text()
        aliases = next(line for line in original.splitlines(True) if line.startswith("aliases:"))
        for replacement in ("aliases: []\n", "aliases: [ ]\n", "aliases:\n", "aliases: ~\n", ""):
            with self.subTest(replacement=replacement):
                self.note.write_text(original.replace(aliases, replacement, 1), encoding="utf-8")
                output = self.run_check(1, "ALIASES P-001: no search aliases")
                self.assertIn("index and notes agree", output)

    def test_search_aliases_flow_or_block(self):
        original = self.note.read_text()
        aliases = next(line for line in original.splitlines(True) if line.startswith("aliases:"))
        for replacement in ("aliases: [P-007]\n", 'aliases: ["HTTP 504: gateway timeout", search slow]\n',
                            "aliases:\n  - request timed out\n  - P-007\n"):
            with self.subTest(replacement=replacement):
                self.note.write_text(original.replace(aliases, replacement, 1), encoding="utf-8")
                self.assertNotIn("ALIASES", self.run_check())

    def test_aliases_must_be_a_valid_yaml_list(self):
        original = self.note.read_text()
        aliases = next(line for line in original.splitlines(True) if line.startswith("aliases:"))
        cases = (
            # The P-025 line of 2026-12-07: an unquoted :1001 is a PyYAML ParserError.
            ("aliases: [DISPLAY, gui.conf, :1001, :1002, NoMachine display number]\n", False),
            ("aliases: [DISPLAY, gui.conf, ':1001', \":1002\", NoMachine display number]\n", True),
            ("aliases: [HTTP 504: gateway timeout, search slow]\n", False),
            ("aliases: ['HTTP 504: gateway timeout', search slow]\n", True),
            ("aliases: [search slow, request timed out\n", False),
            ("aliases: [search slow], extra]\n", False),
            ("aliases: ['search slow, request timed out]\n", False),
            ("aliases: [\"search slow', request]\n", False),
            ("aliases: [6ea0b1f7, 497, search slow]\n", True),
            ("aliases:\n  - :1001\n  - search slow\n", False),
            ("aliases:\n  - ':1001'\n  - search slow\n", True),
            ("aliases:\n  - HTTP 504: gateway timeout\n", False),
            ("aliases: search slow\n", False),
        )
        for replacement, valid in cases:
            with self.subTest(replacement=replacement):
                self.note.write_text(original.replace(aliases, replacement, 1), encoding="utf-8")
                if valid:
                    self.assertNotIn("ALIASES", self.run_check())
                else:
                    self.run_check(1, "ALIASES P-001: aliases is not a valid YAML list")

    def test_aliases_check_agrees_with_pyyaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed; the checker itself stays stdlib only")
        fixtures = (
            "[a, b]", "[a, b,]", "[a ,b]", "[a] # comment", "[a,,b]", "[ , ]", "[a, b", "[a]b]",
            "[:1001]", "[':1001']", "[\":1001\"]", "[a: b]", "['a: b']", "[a:]", "[a #b]", "[a#b]",
            "['it''s', \"say \\\"hi\\\"\"]", "['a' b]", "[\"a]", "[a, [b]]", "[a, {b}]", "[foo[1]]",
            "[@x]", "[`x`]", "[%x]", "[&x]", "[*x]", "[!x]", "[|x]", "[>x]", "[?x]", "[- x]", "[-x]",
            "[a@b, a%b, a'b, a\"b, x::y, http://x, retention:snapshot_days, .pytest_cache]",
            "[6ea0b1f7, 497, 06501277]", "search slow", "\n  - a\n  - ':1001'", "\n  - a\n  - b: c",
        )
        for value in fixtures:
            with self.subTest(value=value):
                text = f"---\nid: P-001\naliases: {value}\n---\n"
                try:
                    loaded = yaml.safe_load(text.split("---")[1])["aliases"]
                    # A search key is a string or number; nested lists, mappings and nulls are not.
                    expected = isinstance(loaded, list) and bool(loaded) and all(
                        isinstance(item, (str, int, float)) for item in loaded)
                except yaml.YAMLError:
                    expected = False
                self.assertEqual(checker.alias_problem(text) is None, expected)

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
        self.note.write_text(self.note.read_text().replace(
            "- **Open:** none", "- **Open:** confirm real scheduled run", 1), encoding="utf-8")
        fields = [fields for _, _, fields in checker.attempts(self.note.read_text())]
        self.assertIn("replaced by", fields[0]["Kept"])
        self.assertEqual(fields[1]["Open"], "none")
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

    def test_punctuated_closed_dispositions(self):
        original = self.note.read_text()
        original_index = self.index.read_text()
        for marker in ("none", "no", "-", "none (explicit fixture evidence linked above)"):
            for punctuation in (".", "!", "?"):
                with self.subTest(marker=marker, punctuation=punctuation):
                    self.note.write_text(original, encoding="utf-8")
                    self.change(self.note, "- **Open:** none", "- **Open:** " + marker + punctuation)
                    self.index.write_text(original_index.replace("| none |", "| none" + punctuation + " |"),
                                          encoding="utf-8")
                    self.run_check()

    def test_closure_markers_do_not_accept_arbitrary_prose(self):
        original = self.note.read_text()
        for value in ("none yet.", "none (check evidence). still waiting", "no evidence available!", "pending."):
            with self.subTest(value=value):
                self.note.write_text(original, encoding="utf-8")
                self.change(self.note, "- **Open:** none", "- **Open:** " + value)
                self.run_check(1, "resolved, but an attempt is still pending or open")

    def test_punctuated_closure_never_substitutes_for_observed(self):
        original = self.note.read_text()
        observed = next(line for line in original.splitlines(True) if line.startswith("- **Observed:**"))
        for observation in ("", "- **Observed:**\n", "- **Observed:** pending.\n",
                            "- **Observed:** none.\n", "- **Observed:** no!\n", "- **Observed:** -?\n",
                            "- **Observed:** none (explicit evidence).\n"):
            with self.subTest(observation=observation):
                self.note.write_text(original.replace(observed, observation, 1).replace(
                    "- **Open:** none", "- **Open:** none (superseded by next attempt; evidence above).", 1),
                    encoding="utf-8")
                self.run_check(1, "resolved, but an attempt is still pending or open")

    def test_extra_unescaped_pipe_is_malformed(self):
        self.change(self.index, "| none |", "| none | extra |")
        self.run_check(1, "expected 4 index cells")

    def test_escaped_pipes_in_free_text_cells(self):
        self.change(self.index, "Search provider timeout;", r"Search HTTP 502 \| 504;")
        self.change(self.index, "next nightly job completes; regression checks pass",
                    r"next job \| regression checks")
        self.run_check()


if __name__ == "__main__":
    unittest.main()
