<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Ricardodpalmeida/self-improvement-memory/main/.github/assets/banner-dark.jpg">
  <img alt="self-improvement memory: remember what you tried, why, and whether it worked. A memory card for problem P-003, a nightly deploy that fails again, lists three attempts: a retry rejected, a pinned dependency that fixed it, and an upstream fix still waiting for proof." src="https://raw.githubusercontent.com/Ricardodpalmeida/self-improvement-memory/main/.github/assets/banner-light.jpg">
</picture>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT-0" src="https://img.shields.io/badge/license-MIT--0-1F5AA6?style=flat-square"></a>
  <a href="https://github.com/Ricardodpalmeida/self-improvement-memory/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/Ricardodpalmeida/self-improvement-memory?style=flat-square&amp;color=1F5AA6"></a>
  <a href="https://github.com/Ricardodpalmeida/self-improvement-memory/actions/workflows/check.yml"><img alt="Check skill CI" src="https://github.com/Ricardodpalmeida/self-improvement-memory/actions/workflows/check.yml/badge.svg?branch=main"></a>
  <img alt="Agent Skill" src="https://img.shields.io/badge/Agent%20Skill-SKILL.md-18191B?style=flat-square">
  <a href="https://clawhub.ai/ricardodpalmeida/skills/self-improvement-memory"><img alt="On ClawHub" src="https://img.shields.io/badge/ClawHub-self--improvement--memory-6B7280?style=flat-square"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="#see-a-note">See a note</a> · <a href="#does-it-help">Benchmark</a> · <a href="https://ricardodpalmeida.github.io/self-improvement-memory/">Project page</a> · <a href="CHANGELOG.md">Changelog</a>
</p>

Agents fix the same problems more than once. The fix lands in a config file, a prompt or a skill, and the reason behind it is gone by the next session. **Self-Improvement Memory (SIM)** is an Agent Skill that keeps that reason: one Markdown note per recurring problem, with every attempt, its prediction and what actually happened.

- **Stops repeat mistakes.** Before a change, the agent reads what was already tried and skips the directions that failed.
- **Predictions before tests.** Each attempt states what it should fix, so the outcome is checked, not assumed.
- **Evidence, not opinions.** An attempt counts as fixed only with a test, a real run, a log or a person, never the agent's own word.
- **Plain Markdown.** A folder of notes and one index. No database, no server, no vendor.

## Quick start

```bash
npx skills add Ricardodpalmeida/self-improvement-memory
```

The [skills CLI](https://github.com/vercel-labs/skills) installs it for Claude Code, Codex, Cursor, GitHub Copilot, OpenCode and other agents that read Agent Skills. On OpenClaw:

```bash
openclaw skills install @ricardodpalmeida/self-improvement-memory --global
```

The next time a problem comes back, or before the agent changes its own config, instructions, skills or schedules, it reads the memory first. The memory lives in `.sim/` at the root of the project. Agents that maintain the same setup share one folder, for example `~/.openclaw/sim/`.

<details>
<summary>Manual install and agents without skill support</summary>

<br>

| Agent | Install |
| --- | --- |
| Claude Code | `git clone https://github.com/Ricardodpalmeida/self-improvement-memory ~/.claude/skills/self-improvement-memory` |
| Codex | clone into `~/.codex/skills/self-improvement-memory` |
| GitHub Copilot | clone into `~/.copilot/skills/self-improvement-memory` |
| OpenClaw | `openclaw skills install @ricardodpalmeida/self-improvement-memory --global` (from [ClawHub](https://clawhub.ai/ricardodpalmeida/skills/self-improvement-memory)) |

For an agent without skill support, clone the folder anywhere and add one line to its instruction file (`AGENTS.md`, `CLAUDE.md` or similar): *before changing this setup and after validating a change, follow `<path>/SKILL.md`*. To move the memory, name another folder in your agents' instructions.

</details>

## How it works

| When | The agent |
| --- | --- |
| **Before a change** | Searches the notes and `index.md` for the symptom, error text and component, then reads only the matching notes and index rows. Treats past attempts as evidence, not orders, weighed by how close their agent, model and version are. Retries a failed direction only with new evidence, and reads why a rule was added before removing it. |
| **Before the test** | Appends the attempt: what it changes, why, and what it predicts, as checks that can pass or fail. |
| **After validation** | Sorts each check into fixed, missed or still open, with outside evidence, and updates the index line in the same change. |

Notes are append-only: a replaced fix stays in the note, so the next reader sees what was tried and why it went. `scripts/check_sim.py` checks, read-only, that the index and the notes agree and that every note has search aliases, and lists the predictions still open.

## See a note

The index keeps one short row per problem; the agent searches it with the notes and reads only the rows that match. Each row points to one problem (from the [example folder](examples/sim/index.md)):

| Note | Status | What it covers | Open predictions | Last attempt |
| --- | --- | --- | --- | --- |
| [P-001](examples/sim/P-001-search-provider-timeout.md) | resolved | Search provider timeout; larger timeout missed, replacement provider fixed | none | 2026-11-28 |
| [P-002](examples/sim/P-002-nightly-job-after-upgrade.md) | open | Nightly job fails after a dependency upgrade | next nightly job completes; regression checks pass | 2026-11-28 |

Each attempt in a note records the reasoning and the outcome (an invented example):

```markdown
## Attempt 2026-11-20 pin the image library
- **Who:** coding agent session in the web-app repo; build image 3.2
- **What:** pinned the image library to 2.4.1 in requirements.txt
- **Why:** 2.5.0 dropped a codec the thumbnail step loads at import time, so the nightly deploy fails before any test runs; a retry cannot help
- **Predicted:** the nightly deploy passes; the thumbnail tests pass
- **Observed:** nightly run 812 green; thumbnail tests 14/14
- **Fixed:** nightly deploy passes; thumbnail tests pass
- **Missed:** none
- **Open:** none
- **Kept:** yes
```

The [templates](references/templates.md) explain every field, closure and shared writes.

## Does it help?

A paired benchmark ran six recurring problems from a real installation of seven agents through four models, with and without the memory, graded blind against the fix that finally worked:

| | Without memory | With memory |
| --- | --- | --- |
| Reached the working fix, no known trap | 17 of 24 | **22 of 24** |
| Gave a concrete verification step | 20 of 24 | **24 of 24** |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Ricardodpalmeida/self-improvement-memory/main/.github/assets/benchmark-dark.svg">
  <img width="560" alt="Round 1: 17 of 24 successful diagnoses without memory, 22 of 24 with memory. Paired results for all six cases, including ties." src="https://raw.githubusercontent.com/Ricardodpalmeida/self-improvement-memory/main/.github/assets/benchmark-light.svg">
</picture>

- The gain is largest where the cause was recorded only in the memory, and for the smallest model.
- Where an earlier report already held the fix, both conditions found it.
- A second round with two large models from another vendor gave 8 of 12 without the memory and 10 of 12 with it. Again, all of the gain came from the case whose cause was recorded only in the memory.

Method, per-case results and limits are in [BENCHMARK.md](BENCHMARK.md).

<details>
<summary>Round 2 chart</summary>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Ricardodpalmeida/self-improvement-memory/main/.github/assets/benchmark-round2-dark.svg">
  <img width="480" alt="Round 2: 8 of 12 successful diagnoses without memory, 10 of 12 with memory. Paired results for all six cases, including ties." src="https://raw.githubusercontent.com/Ricardodpalmeida/self-improvement-memory/main/.github/assets/benchmark-round2-light.svg">
</picture>

</details>

## Research basis

SIM is an independent implementation of the idea in *Self-Improvement Memory Enables Continual Recursive Self-Improvement* ([Yu et al., 2026, arXiv:2611.18856](https://arxiv.org/abs/2611.18856)). It is not affiliated with or endorsed by the authors or their employers.

- In the paper, harness optimizers that kept a record of each problem, the edits tried and their predicted and observed outcomes finished higher than optimizers that kept only the evolved harness, in all ten benchmark and model transitions tested, and by 2.36 points on average across ten paired coding runs (p = 0.003).
- Keeping only the diagnosis, without the attempts and outcomes, gave mixed results: the evidence is what helps.
- SIM stores that record the simple way: append-only plain text, read on demand with search, never loaded whole into the prompt ([GrepMem, Yang et al., 2026](https://arxiv.org/abs/2611.25123)).

## FAQ

<details>
<summary>Does the memory fill up the agent's context?</summary>

<br>

No. The agent searches the notes and the index for the symptom and opens only the notes and index rows that match. It reads the whole index only when the search finds nothing.

</details>

<details>
<summary>What goes into a note?</summary>

<br>

Descriptions of changes and links to evidence. Never logs, secrets or personal data.

</details>

<details>
<summary>Can several agents share one memory?</summary>

<br>

Yes. Agents that maintain the same setup share one folder. The [templates](references/templates.md) include guidance for shared writes.

</details>

<details>
<summary>Does it need Python?</summary>

<br>

Only for the optional read-only checker, `scripts/check_sim.py`, which uses the standard library. The memory itself is plain Markdown.

</details>

## What is inside

```
SKILL.md                   when to use the memory and the before and after steps
references/templates.md    templates, closure and shared-write guidance
scripts/check_sim.py       read-only identity/index/aliases consistency check
examples/                  invented notes and local HTTP evidence fixture
tests/                     developer-only regressions and equal-information case
docs/                      project page and historical benchmark assets
CITATION.cff               citation metadata
BENCHMARK.md               method and results of the first benchmark
CHANGELOG.md               release notes
```

<details>
<summary>Development checks</summary>

<br>

Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v`, `python3 scripts/check_sim.py examples/sim` and `python3 examples/reproduce_search_case.py`. Tests use synthetic temporary folders and remove them on exit. See [tests/README.md](tests/README.md) for the equal-information case and checker limits. No extra runtime dependencies are needed; CI uses PyYAML only to validate skill metadata.

</details>

## License

[MIT-0](LICENSE). Use, share, modify and redistribute it, including commercially, without an attribution requirement. The same license applies on ClawHub.

## Author

**Ricardo Pacheco Almeida**, Senior AI Tech Lead and Architect and PhD student researching enterprise and solution architectures for generative AI, including multi-agent structures.

[Website](https://me.ricbits.cc/en/) · [LinkedIn](https://www.linkedin.com/in/ricardodpa/) · [GitHub](https://github.com/Ricardodpalmeida) · [ClawHub](https://clawhub.ai/ricardodpalmeida)

More skills by the same author:

| Skill | What it does |
|---|---|
| [data-storycraft](https://github.com/Ricardodpalmeida/data-storycraft-skill) | Turn analysis into charts, slides and reports that make the point |
| [Whetstone](https://github.com/Ricardodpalmeida/whetstone) | Scale your coding agent's engineering care to the risk of each change |
| [Excalidraw Diagrams](https://github.com/Ricardodpalmeida/openclaw-excalidraw-diagrams) | Draw clean, hand-drawn Excalidraw diagrams for Obsidian or excalidraw.com |
| [Book Capture for Obsidian](https://github.com/Ricardodpalmeida/book-capture-obsidian-skill) | Turn photos, ISBNs or Goodreads exports into Obsidian book notes |
| [Microsoft Learn MCP](https://github.com/Ricardodpalmeida/openclaw-mslearn-mcp) | Ground Microsoft answers in current Learn docs and code samples |
| [Multi-cloud Docs](https://github.com/Ricardodpalmeida/multicloud-docs) | Ground cloud and AI platform answers in each vendor's own current docs |
| [LadybugDB openCypher](https://clawhub.ai/ricardodpalmeida/skills/ladybug-opencypher-updated) | Work with LadybugDB property graphs using openCypher and Python |
