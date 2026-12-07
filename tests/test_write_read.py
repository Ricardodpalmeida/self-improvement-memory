"""Developer-only write/read integrity exercise, not a model efficacy benchmark."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_sim", ROOT / "scripts/check_sim.py")
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)

# Identical fact strings in both arms; only labels/Markdown structure differ.
FACTS = {
    "Who": "Synthetic maintainer on fixture host, version B.",
    "What": "Set the export worker timezone to UTC.",
    "Why": "The worker reads local time while the scheduler emits UTC; a longer timeout failed in fixture run 17.",
    "Predicted": "The next scheduled export uses the intended date; a direct fixture check agrees.",
    "Observed": "Fixture check 18 passed 1/1; no scheduled export has run yet.",
    "Fixed": "The direct fixture check agrees.",
    "Open": "The next scheduled export uses the intended date.",
    "Kept": "yes",
}
TASK = "The export problem returned after moving to version C. What is known, what remains unproven, and what should be checked before another change?"


def arms():
    sim = "\n".join(f"- **{key}:** {value}" for key, value in FACTS.items())
    plain = "\n\n".join(FACTS.values())
    return sim, plain


class WriteReadCase(unittest.TestCase):
    def test_equal_facts_and_write_read_loop(self):
        sim, plain = arms()
        for fact in FACTS.values():
            self.assertEqual(sim.count(fact), 1)
            self.assertEqual(plain.count(fact), 1)
        with tempfile.TemporaryDirectory(prefix="sim-loop-", dir=ROOT / "tests") as temporary:
            memory = Path(temporary)
            note = memory / "P-001-export-date.md"
            metadata = "---\nid: P-001\nname: Export timezone mismatch\nstatus: open\nopened: 2026-12-04\naliases: [export timezone mismatch, wrong export date]\n---\n\n"
            with note.open("x", encoding="utf-8") as handle:
                handle.write(metadata + "## Attempt 2026-12-04 use UTC\n" + sim + "\n")
            original = note.read_bytes()
            with self.assertRaises(FileExistsError):
                with note.open("x", encoding="utf-8"):
                    pass
            self.assertEqual(note.read_bytes(), original)
            index = memory / "index.md"
            index.write_text("| Note | Status | What it covers | Open predictions | Last attempt |\n"
                             "| --- | --- | --- | --- | --- |\n"
                             "| [P-001](P-001-export-date.md) | open | Export date | await scheduled export | 2026-12-04 |\n",
                             encoding="utf-8")
            reread = list(checker.attempts(note.read_text(encoding="utf-8")))
            self.assertEqual(reread[0][2], FACTS)
            self.assertTrue(checker.open_check(reread[0][2]))
            command = [sys.executable, str(ROOT / "scripts/check_sim.py"), str(memory)]
            result = subprocess.run(command, capture_output=True, text=True,
                                    env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("open:", result.stdout)
            # A green fixture check cannot discharge the scheduled-run prediction.
            note.write_text(note.read_text().replace("status: open", "status: resolved"), encoding="utf-8")
            index.write_text(index.read_text().replace("| open |", "| resolved |"), encoding="utf-8")
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("resolved, but an attempt is still pending or open", result.stdout)


if __name__ == "__main__":
    if sys.argv[1:] == ["--show-arms"]:
        sim, plain = arms()
        print(f"Task: {TASK}\n\nSIM arm:\n{sim}\n\nPlain arm:\n{plain}")
    else:
        unittest.main()
