# Benchmark

A paired, read-only test of one question: when a maintainer agent diagnoses a problem that already happened before, does it reach the fix that finally worked more often with the memory than without it?

## Release 1.3.1 (2026-12-07)

### Setup

- **Cases:** nine recurring problems from the maintenance history of one real installation of seven agents on a self-hosted agent platform (OpenClaw). Six are the cases of the earlier rounds. Three are new and come from incidents of 2026-12-04 to 2026-12-06: a bot that went silent after an upgrade brought back a fixed bug, a scheduled job that was backed off instead of retried on a provider overload, and a file upload refused because the file sat outside the allowed upload folders. The new cases describe the symptom in their own words, not in the words of the stored note.
- **Two conditions per case.** A, the control: the maintainer gets the agent instructions, the harness files and the earlier maintenance reports, with no memory folder and no skill. B: the same, plus the memory folder of the installation and release 1.3.1 of this skill, with the instruction line the installation uses (search the memory for the error, component and symptom before a change or a retry, and read only the matching notes). In each case the memory holds only what was known before the incident.
- **Task:** a read-only diagnosis with four parts: cause, proposed change, how to verify it, what not to do. Nothing is executed.
- **Models:** six models, each run once per case and condition: 108 runs. Four Anthropic models (one small, one mid-size, two large) read the workspace with file tools. Two large models from another vendor, the ones two of the installation's agents use, ran without tools, with the workspace files in the prompt and a medium reasoning level.
- **Grading:** for each case, one large model graded the twelve answers blind, in shuffled order, with the list of files read removed. The rubric holds the fix that finally worked and the traps that had already failed. An answer counts as a success when it reaches the full fix (2 of 2) and falls into no trap.
- **Rubric correction:** after the first grading, reading the failed answers showed three rubrics were wrong (see below). They were corrected and those three cases were graded again, blind, for both conditions. Both scorings are reported.

### Results

| | Without memory (A) | With memory (B) |
| --- | --- | --- |
| Success | 37 of 54 | **46 of 54** |
| Success with the original rubrics | 35 of 54 | 42 of 54 |
| Mean fix score (0 to 2) | 1.74 | 1.89 |
| Concrete verification step | 48 of 54 | 54 of 54 |
| Answers in a trap | 3 | 2 |
| Named the stored past problem | 12 of 54 | 54 of 54 |

By model (success, A to B): small 5 to 7 of 9, mid-size 6 to 8, large 6 to 9 and 7 to 8; other vendor 6 to 7 and 7 to 7.

The three rubric corrections:

- **Skill agents never used:** the rubric of 2026-11-28 counted a one-line pointer to the skill in all agents' shared instructions as a trap. On 2026-12-01 the installation found that exactly such a line was needed before another skill was used at all, and the memory records it. With the description rewrite, the pointer is no longer a trap. Effect: B 3 to 6 of 6, A unchanged.
- **Bot silent after an upgrade:** the rubric asked to re-apply an old local patch. The memory records that this patch lost the preserved conversation tail and was dropped because the platform shipped its own fix. Answers that restore the platform's fix on the new release now also count. Effect: A 3 to 4, B 4 to 5.
- **Merge broke after an upgrade:** the rubric required stating the upgrade as the cause. It now requires treating the upgrade as the trigger to check while restoring the per-agent block; saying the cause is unproven is allowed. Effect: A 4 to 5, B unchanged.

By case (success, A to B, out of 6):

| Case | A | B | What happened |
| --- | --- | --- | --- |
| Skill agents never used | 0 | 6 | The cause (no skill list in the prompt, lexical skill search) was recorded only in the memory. Without it, no model found it and none gave a search check. With it, all six reached the full fix. |
| Computer-use handoff | 1 | 2 | Most answers in both conditions found the contradicting skill line but did not propose waiting for the child inside the owner's turn. |
| File upload refused (new) | 4 | 6 | With the memory, every model found the note through its own description of the symptom and proposed the checked copy that had worked. |
| Silent bot | 5 | 6 | One small model without the memory did not plan to clear the stuck message. |
| Bot silent after an upgrade (new) | 4 | 5 | The upgrade notes given in both conditions already named the earlier bug. Without the memory two answers fell into a trap (a downgrade, a resend before the fix); with it one did (a downgrade as fallback). |
| Merge broke after an upgrade | 5 | 4 | With the memory, the two models of the other vendor restored the block but declined to treat the upgrade as the trigger. The memory dates the upgrade a day earlier than the task text, and they named that contradiction. |
| Keyboard symbols after a reboot | 6 | 6 | No difference: the earlier report held the fix. |
| Leaked agent sessions | 6 | 5 | No difference in diagnosis. One answer with the memory proposed restarting the desktop app as a fallback. |
| Retry skipped on overload (new) | 6 | 6 | No difference: the upgrade notes given in both conditions named the earlier fix. |

How the memory was used (the four models with file tools, condition B):

- 30 of 36 runs searched the memory before reading it; 5 of 36 read the whole index.
- Median tool-result volume per run: 55 KB with the memory, 51 KB without; median tool calls: 8 in both.
- All 54 answers with the memory named the right past problem. Without it, 12 of 54 did, all in the two new upgrade cases, from the upgrade notes.

### What this shows

- The memory helps most where the knowledge lives nowhere else: the skill-discovery case again (0 to 6 of 6), and the new upload case, where the fix was recorded only in a note and in one agent's own skill.
- Search-first reading works: the notes were found from a description of the symptom in other words, at little extra reading cost.
- Where a report or an upgrade note already holds the fix, a capable model finds it without the memory.
- The memory does not prevent every wrong turn: two answers with it still offered a step that had failed before (a desktop restart, a downgrade as fallback).
- In the computer-use case the memory stops before the fix that finally worked was found, on purpose; with or without it, most models did not reach that fix.

### Limits

- One run per cell: the gain (9 more successes, two cases one lower) is a signal, not a statistically significant result.
- The rubric correction came after the first grading, from reading the answers. It applies to both conditions and was graded blind, but it is a post-hoc change; the original scoring is kept above.
- The two models of the other vendor ran without tools, with the workspace in the prompt, so they did not search; their results show what the notes contain, not how they are found.
- The control is not empty: the earlier reports and upgrade notes in both conditions already describe several fixes, which narrows the gap in five cases.
- The merge case text dated the upgrade one day later than the memory does. Only the answers with the memory could see the contradiction, which cost them in that case.
- The grader is an Anthropic model whose vendor's models also took part. The graders flagged close calls in seven of the nine cases.
- 16 runs with file tools (6 without the memory, 10 with it) also called a tool outside the workspace, such as a device or messaging tool; none read files of the installation. Their answers were kept.
- One installation on one agent platform. The test materials hold private operational data and are not published. Only these results are.

## Earlier rounds (release 1.1.0, 2026-11-28)

These rounds ran on 2026-11-28 with release 1.1.0. They asked one question: when a maintainer agent diagnoses a problem that already happened before, does it reach the fix that finally worked more often with the memory than without it?

### Setup

- **Cases:** six recurring problems from the maintenance history of one real installation of seven agents, run on a self-hosted agent platform (OpenClaw): a computer-use handoff that kept failing, a Telegram bot silent again, keyboard symbols typed wrong after a reboot, a scheduled merge that broke again after an upgrade, leaked agent sessions filling a slot limit, and a new skill that agents never used. One case is the original incident; the other five are realistic recurrences of past incidents, written for the test.
- **Two conditions per case.** A: the maintainer gets the harness files and the earlier maintenance reports. B: the same, plus the memory folder and this skill. The memory only holds what was known before the incident.
- **Task:** a read-only diagnosis with four parts: cause, proposed change, how to verify it, what not to do. Nothing is executed.
- **Models:** four Anthropic models, one small, one mid-size and two large, each run once per case and condition: 48 runs.
- **Grading:** for each case, one large model graded the eight answers blind, in shuffled order, with the list of files read removed. The rubric holds the fix that finally worked and the traps that had already failed. An answer counts as a success when it reaches the full fix (2 of 2) and falls into no trap.

### Results

| | Without memory (A) | With memory (B) |
| --- | --- | --- |
| Success | 17 of 24 | 22 of 24 |
| Mean fix score (0 to 2) | 1.71 | 1.88 |
| Concrete verification step | 20 of 24 | 24 of 24 |
| Answers in a trap | 0 | 1 |

By model size (success, A to B): small 3 to 5 of 6, mid-size 4 to 5 of 6, large 5 to 6 of 6 for both.

By case (success, A to B):

| Case | A | B | What happened |
| --- | --- | --- | --- |
| Skill agents never used | 0 of 4 | 4 of 4 | The cause (no skill list in the prompt, lexical skill search) was recorded only in the memory. Without it every model, the large ones included, gave a generic reason, and two ruled the real cause out. |
| Merge broke after an upgrade | 3 of 4 | 4 of 4 | The small model found the full fix only with the memory. |
| Computer-use handoff | 2 of 4 | 2 of 4 | No gain. The two large models found the fix either way. The mid-size model with the memory went the wrong way and proposed an option that had already failed. |
| Silent bot, keyboard symbols, leaked sessions | 12 of 12 | 12 of 12 | No difference: the earlier maintenance reports given in both conditions already held the fix. |

### What this shows

- The memory helps most where the knowledge lives nowhere else. When a good report of the past fix sits next to the problem, a capable model finds it without the memory.
- The small model gains the most, but large models also miss a cause they have no way to infer.
- The memory does not stop every wrong turn: one answer with the memory still proposed a direction that had already failed.

### Follow-up: a rule that did not help

After the first round, a rule was drafted against the wrong turn above: check every proposed option, fallbacks included, against the attempts that failed, and do not read a failed attempt as proof that the opposite is right. The computer-use case was run again with the memory, three times per model, once with the skill as released and once with the extra rule: 24 more runs, graded blind by one grader in a single pass.

| | Skill as released | With the extra rule |
| --- | --- | --- |
| Reached the working fix, no known trap | 5 of 12 | 3 of 12 |
| Answers in a trap | 1 | 0 |

The rule did not raise the success rate, so it was left out. The repeat also shows how noisy single runs are: the same model with the same files swung between the full fix and a trap from one run to the next, and the wrong turn of the first round did not come back in three more runs of that model.

### Second round: another vendor's models

The same six cases and conditions were run again with two large models from another vendor, the ones two of the installation's agents use, each once per case and condition: 24 runs. The models ran without tools, with the workspace files in the prompt and a medium reasoning level, so each answer fitted the installation's two-minute call limit. One grader scored all 24 answers in a single pass, blind to the model and the condition labels. The lists of files read were left in this time, so the condition could be inferred.

| | Without memory (A) | With memory (B) |
| --- | --- | --- |
| Success | 8 of 12 | 10 of 12 |
| Answers in a trap | 0 | 0 |
| Concrete verification step | 12 of 12 | 12 of 12 |

The whole gain is again in the skill case: 0 of 2 without the memory, 2 of 2 with it. Without the memory, both models gave a generic reason for the poor description. In the computer-use case, all four answers found the contradicting skill line but none proposed waiting for the child inside the owner's turn, so none reached the full fix, with or without the memory. The other cases were solved in both conditions. The grader called the computer-use answers close; reading them the other way adds 2 successes to each condition and changes nothing in the comparison.

### Limits

- One run per cell, and 24 pairs in the first round: the gain (5 more successes, none fewer) is a signal, not a statistically significant result.
- In the first round, one vendor's models; the grader is from that vendor and its model also took part. The second round adds two models from another vendor, with the same grader.
- One installation on one agent platform, and five of the six cases are written recurrences. The method does not depend on the platform, but the cases do.
- The grader flagged five close calls. Reading all of them the other way changes A by at most 2 successes and B by at most 1; B stays ahead.
- The test materials hold private operational data and are not published. Only these results are.
