# Templates

Use these templates when creating notes or the index; consult the guidance below for shared writes or closing attempts.

## Note

```markdown
---
id: P-NNN
name: <one-line root-cause hypothesis>
status: open | resolved | parked
opened: YYYY-MM-DD
aliases: [<literal error text>, <job, tool, script or file id>, <symptom in plain words>]
---

## Attempt YYYY-MM-DD <short title>
- **Who:** <agent, session or person> on <machine or project>; model and version if known
- **What:** <change and files>
- **Why:** <rationale>
- **Predicted:** <checks that should pass after the change, and how each is checked>
- **Observed:** pending | <evidence: test, run id, log line; passed/total when a test ran>
- **Fixed:** <predicted checks that passed>
- **Missed:** <predicted checks that failed>
- **Open:** <predicted checks not yet seen, or none>
- **Kept:** yes | reverted | replaced by <attempt>
- **Links:** <backup, report, commit, PR>
- **Backfilled:** no
```

Fill `aliases` with search keys: the literal error or log text, the ids of the job, tool, script or file, and the symptom as a user or agent would describe it (for example `bot silent`). Add keys when an attempt shows a new symptom; keep merged ids there too. Quote a key that contains `: `, `,` or ` #`, starts with a YAML indicator such as `:`, `@`, `[` or `{`, or is only digits (for example `':1001'`). `scripts/check_sim.py` reports a note without aliases or whose `aliases` is not a valid YAML list.

Keep **What**, **Why**, **Predicted**, **Observed** and **Kept**. Set **Observed** to `pending` until there is concrete external evidence. After that, empty auxiliary fields (**Fixed**, **Missed**, **Open**, **Links**, **Backfilled**) may be omitted when they mean `none` or `no`; preserve any nonempty checks and evidence links. Set **Backfilled** to `yes` for attempts reconstructed later. Older notes may lack **Fixed**, **Missed** and **Open**; leave them as they are. Missing **Observed** never proves success.

Replacing an attempt only changes **Kept**; its open checks stay open until explicitly disposed of with evidence. For an obsolete check, retain its text in the disposition, for example `Open: none (old route check superseded by Attempt 2026-12-04; replacement test run 42 linked above)`. This records why the check no longer applies; it does not claim that the old prediction passed. The checker recognizes `none`, `no`, `-` and those markers followed by a parenthesized disposition, optionally ending in `.`, `!` or `?`. It cannot judge whether the reason is sound.

## Shared writes

Use the host’s existing serialization when available. Before choosing an ID or editing an index row, reread the index and directory. Exclusive file creation can protect a new path, but different slugs can still collide on an ID, and it does not serialize index edits. Without coordination, pause overlapping writes or reconcile them before claiming completion.

On collision, preserve both histories. Give distinct problems unused IDs and matching filenames/rows; for the same problem, retain both histories and add the old ID to the surviving note’s `aliases`. Do not overwrite another writer’s index changes. Reread, reconcile and run the checker after updating. This convention detects/reconciles conflicts; it is not collision-proof concurrency.

## Index

Keep every cell short: agents search the index and read the matching rows, so a long row costs context each time it matches. **What it covers** is one sentence; **Open predictions** is a short list of the open checks by number or phrase, for example `(2) next nightly run; (3) regression suite`. Details stay in the note.

In **What it covers**, name the problem (its symptom and component) so a search for the symptom finds the row; the outcome may follow. Summarize every still-open check and pending observation across all attempts, including replaced ones. Use `none` only when none remain. Wording may differ from the note; the checker compares presence of open/pending work, not the meaning or completeness of a summary. Escape literal pipes in free-text cells as `\|`.

```markdown
# Self-Improvement Memory

| Note | Status | What it covers | Open predictions | Last attempt |
| --- | --- | --- | --- | --- |
| [P-001](P-001-<slug>.md) | open | <problem: symptom and component> | <short list, or none> | YYYY-MM-DD |
```
