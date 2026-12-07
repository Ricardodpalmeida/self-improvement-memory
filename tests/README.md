# Developer checks

Run from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 scripts/check_sim.py examples/sim
python3 examples/reproduce_search_case.py
```

Tests use synthetic folders under `tests/`, removed on exit. Checker CLI cases compare file bytes before and after to verify read-only behavior. Permission failures are injected because OS permission tests depend on the caller’s privileges.

## Equal-information case

`test_write_read.py` gives a SIM arm and an unstructured-text arm the same exact fact strings. Print both with `python3 tests/test_write_read.py --show-arms`. The case includes a failed timeout direction, a partial fixture success, a still-unseen scheduled run and a version change. It is separate from the historical benchmark.

The automated exercise checks fact parity, exclusive creation preserving an existing note, write/read field retention, index paraphrases and rejection of premature resolution through the real checker CLI. It measures storage/consistency behavior only.

For a later held-out model comparison, send the same task and one arm to isolated sessions using the same model and effort, counterbalance arm order, and grade blind on whether the answer retains the failed timeout evidence, distinguishes fixture proof from scheduled-run proof, rechecks version applicability and proposes a concrete verification. Record each response and grading separately. This case has no executed model scores and one scenario cannot establish general efficacy.

## Checker boundaries

The checker accepts legacy absent auxiliary fields; new notes should follow the template. An absent, empty, `pending`, `none`, `no` or `-` observation cannot support resolution. Explicit `Open: none (reason/evidence)` closes a check structurally, even on a replaced attempt; a final `.`, `!` or `?` is allowed. The maintainer must assess that disposition.

Index parity checks whether any open check or pending observation exists across all attempts. It permits paraphrases and escaped literal pipes (`\|`) in free-text cells, rejects extra/missing unescaped delimiters, and cannot verify that a summary covers every risk. The small frontmatter reader supports the existing simple key/value note convention, not full YAML. It reports a note whose `aliases` is missing or empty (`[]`, `~`, an empty block list) or is not a valid YAML list of plain or quoted keys (a small tokenizer, cross-checked against PyYAML when it is installed); it cannot judge whether the keys are words a reader would search for. It cannot verify evidence truth, append-only histories or concurrent-writer safety. No lock service or database is introduced.

Keep this directory out of curated installed skill payloads. Runtime files are `SKILL.md`, `references/templates.md`, `scripts/check_sim.py` and `LICENSE`; this repository has no archive-building workflow.
