# Research harness redesign

Phase P0: audit and proposal, 2026-12-28. Revised the same day with the decisions in section 12. Nothing here is implemented.

## Summary

Replace campaigns with experiments. Keep three kinds of written record (a goal, a methods file, one page per experiment) and generate everything else.

- **People and agents write** `GOAL.md`, `METHODS.md` and `experiments/<name>/README.md`.
- **A small run wrapper records** the command, code version, times, exit status and output of each run.
- **A small build script generates** the dashboard from those files. Nobody edits the dashboard.
- **Five skills** cover planning, experiments, audit, figures and papers.

The page design follows Wenhao Chai's question-first template. The code does not: his site has no published licence, and its pages are hand-written HTML tied to one site and cluster. We follow his visual design and structure as closely as possible in our own code, on top of Markdown.

Tracking is local files only. There are no external services, databases or tracker integrations.

## 1. Audit of this repository

The repository has 34 tracked files, all Markdown apart from `LICENSE`, `.gitignore` and empty-directory markers. It contains no code and no scientific results, so the template itself has nothing to convert.

### What works

| Keep | Why |
| --- | --- |
| Honest reporting: negatives preserved, unknown is not zero, finished is not successful | The most valuable content here; few templates state it |
| Deciding criteria before seeing held-out results | Protects against fitting the claim to the data |
| Original goal preserved, changes dated | The right idea for drift, though underpowered (below) |
| Skippable setup in `start.md` | A project can start with unknowns |
| Budget and authorization before expensive runs | Prevents runaway spending by agents |
| Device and process safety; secrets and data kept out of Git | Needed on shared machines |
| Plotting rules on uncertainty and independent units | Complements the Princeton guide, which covers appearance |

### What costs too much

| Problem | Evidence |
| --- | --- |
| Slow session start | `AGENTS.md` asks for seven root files first. With `AGENTS.md` that is about 1,930 words before any experiment is opened |
| One run, many edits | An attempt touches up to six records: `console.txt`, root `LOG`, campaign `RUN_LOG`, `RESULTS`, `CAMPAIGN` spend, and the protocol's spend table |
| Creating a campaign touches five files | Protocol, `RESULTS`, `RUN_LOG`, `CAMPAIGN`, root `README` |
| Forms before thinking | The protocol template has 23 lines marked TODO; `PROJECT.md` has 17 |
| Provenance typed by hand | Commit, times, command and spend are all things a script can record more reliably |
| Rules repeated | Budget or spend is mentioned in 15 Markdown files |
| Skills restate `AGENTS.md` | The four skills are 15 lines each and mostly point back to the rules |
| Skills may not load | Claude Code did not list the four `.agents/skills` in this session. It needs a `.claude/skills` path |

### What lets goals drift

1. **The next step has no single home.** It is requested in `PROJECT`, `PLAN`, `BOOKKEEPING`, `RESULTS`, `RUN_LOG` and `LOG`. Agents will find conflicting answers.
2. **The goal is separate from the roadmap.** `GOAL.md` can stay intact while `PLAN.md` wanders.
3. **There is no place for side observations.** An interesting anomaly is either lost or becomes the new work.
4. **There is no rule for returning from a detour.** Debugging has a start but no defined end.
5. **"One hypothesis per campaign" fragments the story.** Follow-up questions become new campaigns, far from the setting that raised them.

### Decision for each file

| Current | Decision |
| --- | --- |
| `README.md` | Simplify: what this is, how to start, where things are |
| `AGENTS.md` | Rewrite to about 80 lines, including a short project-facts section |
| `GOAL.md` | Expand to hold scope, completion criteria, roadmap, current focus and parked ideas |
| `PLAN.md` | Merge into `GOAL.md` |
| `PROJECT.md` | Remove; facts agents need go in `AGENTS.md`, experiment settings go in the experiment |
| `start.md` | Merge into the `research-plan` skill, with a short version in `README` |
| `BOOKKEEPING.md`, `FINDINGS.md`, `CAMPAIGN.md` | Remove; the dashboard derives these views from answered questions |
| `LOG.md`, all `RUN_LOG.md` | Remove; replaced by generated run records |
| `PLOTTING.md` | Merge into the `figure` skill |
| `campaigns/` and its templates | Replace with `experiments/` |
| Four skills | Replace with five that contain real procedures (section 7) |
| `.agents/catalog.md` | Remove. Six pinned links do not justify a file; Git history keeps them |
| `configs/`, `data/`, `scripts/`, `src/`, `tests/`, `vendor/` | Stop shipping empty directories; create them when needed. Keep `data/` ignored |
| `LICENSE`, `.gitignore` | Keep; update ignore paths |

Keep the README credit to Michael Y. Li. The surviving idea, a bounded question with a budget and a decision, came from there.

## 2. Reference implementations

### What was inspected

| Source | Version | Licence |
| --- | --- | --- |
| [Experiment Template](https://wenhaochai.com/exps/pretrain-practice-template.html), its CSS and three scripts, 25 live experiment pages | Fetched 2026-12-28 | None found. Treat as all rights reserved |
| [codex-plugins](https://github.com/wenhaochai/codex-plugins) | `9d5a4eb` | README and plugin manifests say MIT, but there is no licence file. `style` rules 1–12 come from [agent-style](https://github.com/yzhao062/agent-style) under CC BY 4.0 |
| [init-candidates](https://github.com/wenhaochai/init-candidates) | `a878c67` | None at the root. Do not copy |
| [nano-gpic](https://github.com/wenhaochai/nano-gpic) | `c845612` | MIT |
| [figure-guide](https://github.com/zlab-princeton-internal/figure-guide) | `9efba2e` | CC BY 4.0. Some example images come from other papers |
| [writing-guide](https://github.com/zlab-princeton-internal/writing-guide) | `09252b8` | CC BY 4.0 |

Not available: the website's source repository and `claude-plugins` (both returned 404 at the addresses tried), and the scripts that build his run records, which I did not find in the repositories cloned. The live pages were surveyed by script; I did not read every one in full.

### Verified: how his pages work

- **The question is the unit.** Each question has a status tag, a one- or two-sentence answer, figures, and the runs behind it.
- **`exp-org.js` (256 lines) derives the navigation.** It reads the page and a run record, then draws the question map, "Runs behind this question", and the record grouped by question. A run counts as new in the first question whose figure uses it.
- **The map shows** number, question, the first clause of the answer or "Testing", and the date of the first new run.
- **Figures are drawn from generated data files** by `article-charts.js` (950 lines). Long captions move to a "Details" fold.
- **Records are generated**, with run, GPUs, hours, times, figures, code link and W&B link. Per the specification, finished runs come from W&B and live jobs from Slurm's `sacct`.
- **Compute is split** into main runs and other compute, so the two add up to the full cost.
- **Page order:** cover, Setup, Questions, Experiments, Takeaways, Related work, Acknowledgements, Record, Citation.
- **Visual system:** white page, one 760 px column, a contents rail from 1,320 px, Hanken Grotesk, grey text ramp, blue accent, green "Answered" pill, thin rules instead of cards.

### Verified: practice differs from the specification

| Specification | Live pages | Lesson for us |
| --- | --- | --- |
| Two states, Answered and Testing | One page adds "Partly answered"; the 9×9 Go page has Testing questions with provisional answers | Support a provisional answer |
| Every page is organized by question | 22 of 25 pages are | Allow a page with no questions yet |
| Planned figures appear with axes and a status word | Notes on one page mention placeholders approved before runs, so the practice is real. I found no unfilled one to study, and no dedicated function in the chart script | We must design the placeholder's appearance ourselves |
| Figures come from generated data | Several pages also carry custom script to adjust layout and colour | Accept ordinary image files instead of inventing a chart language |

### Inferred, not verified

- Pages are probably edited as HTML by an agent, with each project keeping its own build script. File headers name different scripts for different projects.
- The approach works at scale because one person sets all the conventions. A shared template needs fewer of them.

### What nano-gpic and init-candidates add

- Results sit in small JSON or CSV files next to the code, separate from large artifacts.
- Pinned data revisions, checksums and a smoke test make a result repeatable by others.
- `nano-gpic` includes a scan for secrets before publishing. This is worth offering later as an option.
- `init-candidates` copies the full code for every variant. This is exact but bulky; a commit plus a saved diff is enough for us.

### Where the references should not be followed

| Reference rule | Our position |
| --- | --- |
| Keep seed counts, failed attempts and caveats out of the main text | Adopt the brevity, with a limit: anything that would change how a reader takes the answer stays beside it. Sample size and uncertainty stay in the figure or caption |
| A finished run in no figure gets a figure or leaves the page | Reject. Unused and failed runs stay listed, folded |
| Delete a figure whose runs are dropped | Leave one line saying it was dropped and why |
| Compute axis, H100 columns, Princeton acknowledgement, Slurm, W&B | Specific to his setting; leave out |
| Plot skill uses Palatino | Follow the Princeton guide: Arial or Helvetica |
| Overleaf skill pushes every round without asking | Require approval, unless the user gives standing approval |
| Overleaf skill edits prose directly | Default to suggestions, as Princeton rule LLM.1 recommends |

His skills also show the cost of duplication. `review` cites 15 + 11 style rules while `style` now has 17 + 18. `style` advises against a default contributions list while `paper-overleaf` asks for one. One paper skill avoids this.

## 3. Recommended architecture

```mermaid
flowchart LR
    G["GOAL.md"] --> D["Dashboard<br/>(generated)"]
    M["METHODS.md"] --> D
    E["experiments/*/README.md<br/>setup, questions, answers"] --> D
    R["runs/<br/>(recorded by wrapper)"] --> F["figures/"]
    R --> D
    F --> D
```

Your five concepts map onto three written files and one recorded folder:

| Concept | Where it lives | Reason |
| --- | --- | --- |
| Goal | `GOAL.md` | One file, always read first |
| Methods | `METHODS.md` | Methods span experiments, so they need their own home |
| Experiment | A folder with a `README.md` | GitHub renders it when the folder is opened |
| Question | A heading in that README | A separate file or ID system adds nothing |
| Run | A folder written by the wrapper | Too many and too mechanical to write by hand |

**Runs are matched by label.** A figure's `runs` line matches the `label` field in `run.json`, never the folder name. `size-*` matches several labels, and `other-experiment:size-*` reaches another experiment.

**The example is never shown.** The generator skips `experiments/example/`, which is only the format reference. Copies have other names and appear normally.

There is no link database. A method links to an experiment with an ordinary Markdown link. A figure names the runs it uses.

### The experiment page

This is the main format in the system. It is plain Markdown and also the figure plan.

```markdown
# Scaling on large sparse systems

Serves: roadmap item 2

## Setup
The baseline is ... We change ... Inputs are ... We compare ...

## Questions

### Is the new ordering faster at every size?
Decide: faster if median time drops by at least 10% at every size.

**Answer.** Yes, and the gain grows with size.

![Solve time by matrix size](figures/solve-time.svg)
- x: rows in the matrix (log)
- y: median solve time (s)
- series: baseline, new ordering
- runs: size-*
- caption: Each point is the median of 20 matrices; bars show the middle half.

<details><summary>Details</summary>
Two matrices ran out of memory under both methods.
</details>

### Does the gain survive on ill-conditioned inputs?
**So far.** It appears to, on the first two families.

## Takeaways
## Related work
```

Only the title is required. The rest is added when useful. The generator reads these conventions:

| Written | Shown |
| --- | --- |
| `###` under Questions | A numbered question in the map |
| `**Answer.**` | Answered |
| `**So far.**` | Testing, with a provisional answer |
| `**So far (ready for review).**` | Ready for review, with the proposed answer |
| None of these | Testing |
| An image followed by a list with `x`, `y`, `series`, `runs` | A figure. If the image does not exist, a placeholder with those axes, legend and a status |

**Who writes which.** Agents write `**So far.**` freely, and may write `**Answer.**` for minor and diagnostic questions. A question that supports a main scientific claim (one that bears on **Done when** in `GOAL.md`) stays at `**So far.**` until you have reviewed it. If it is unclear whether a claim is a main one, the agent treats it as one. No separate approval field is needed.

The missing-image approach avoids a custom block. The plan is readable on GitHub, and the same line shows the figure once the file exists.

**Alternatives rejected:** YAML front matter (a second place for facts), one file per question (scatters the story), a separate figure manifest (duplicates the page), and a database (nothing here needs one).

## 4. Directory structure and responsibilities

```text
README.md                    what this is and how to start
AGENTS.md                    rules for agents, plus project facts
CLAUDE.md                    one line that imports AGENTS.md
GOAL.md                      objective, scope, done-when, roadmap, focus, parked ideas
METHODS.md                   method designs and their evolution
experiments/
  <name>/
    README.md                setup, questions, figure plans, answers
    figures/                 plotting scripts and their outputs
    runs/<time>-<label>/     run.json, console.txt, plan.md,
                             optional metrics.json and metrics.jsonl
tools/
  run.py, test_run.py        records one run; its tests
  dashboard.py, test_dashboard.py   builds the dashboard; its tests
  dashboard.css, .js         page style and small interactions
  katex/, fonts/             bundled formula renderer and font, with licences
.agents/skills/              research-plan, experiment, audit, figure, paper
.claude/skills/<name>        links to the folders above
dashboard/                   generated, ignored by Git
paper/                       optional, created when writing starts
```

Project code goes wherever the project already keeps it. The deepest path holding research records is four levels.

`run.json`, `plan.md` and `metrics.json` are small and tracked in Git by default. `console.txt` and `metrics.jsonl` are too, unless a project's logs are large enough to ignore. Checkpoints and raw data are ignored.

### Every component, justified

| Component | Why needed | Maintained by | Generated? | Status | Simpler option |
| --- | --- | --- | --- | --- | --- |
| `GOAL.md` | Stops drift | Researcher decides; agent edits roadmap and focus | No | Essential | None |
| `AGENTS.md` | Consistent agent behaviour | Researcher; agent proposes | No | Essential | Shorter is better |
| `CLAUDE.md` | Reliable loading in Claude Code | Nobody after setup | No | Small shim | Drop if the import proves unnecessary |
| `METHODS.md` | Keeps untested ideas and the reasons for changes | Agent drafts; researcher decides | No | Optional until a method exists | A section in `GOAL.md` for tiny projects |
| Experiment `README.md` | The scientific record | Agent drafts; researcher reviews answers | No | Essential | None |
| `figures/` | Evidence and paper figures | Agent | Yes, by project scripts | Essential once there are results | None |
| `runs/` | Provenance and cost | Wrapper | Yes | Essential for computational work | Hand-written `run.json` for work not run by command |
| `metrics.json`, `metrics.jsonl` | Final results and values over time, for figures and the run table | Project code | Yes | Optional | Figures can read any project format |
| `run.py` | Replaces six hand-made records | Template | n/a | Recommended | A shell script; loses reliable failure capture |
| `dashboard.py` | The research view | Template | n/a | Recommended; the records work without it | Read the Markdown on GitHub |
| Skills | Procedures that are too long for `AGENTS.md` | Template | No | Optional | Read them as documents |
| `paper/` | Manuscript | Researcher; agent suggests | No | Optional | External Overleaf project |

## 5. Workflow

1. **Start.** The researcher writes a few sentences. The agent drafts `GOAL.md`, marks guesses as guesses, and asks only what blocks the first step.
2. **Develop methods.** Add an entry to `METHODS.md`: the idea, the formulation, the status (idea, active, dropped), and why it changed. Ideas need no experiment.
3. **Design the experiment.** Write Setup, the question, what result would decide it, and the planned figure. Drawing the axes first exposes missing baselines and unclear metrics.
4. **Check before spending.** State expected cost and a stopping limit for anything expensive. Run the smallest check that could reveal a broken pipeline.
5. **Run.** Use the wrapper. It records success and failure alike.
6. **Audit.** Before writing an answer, check the implementation and the science (below).
7. **Answer.** Fill in the figure, write one or two sentences, and put supporting detail in the fold.
8. **Decide.** Update the roadmap and current focus in `GOAL.md`. Continue, stop, or ask the researcher.
9. **Write.** When the completion criteria are met, answered questions and their figures become the paper's experiments section.

Steps can be skipped when they add nothing. A one-off exploratory run needs only step 5.

### Run recording

```bash
python tools/run.py sparse-scaling size-1e6 --devices 1 -- python solve.py --n 1000000
```

The wrapper creates the run folder, passes its path to the program as `RUN_DIR`, streams output to `console.txt`, and writes:

- command, working directory, start and end times, exit code;
- Git commit, plus a patch if there are uncommitted changes to tracked files, and a list of untracked files;
- the CPU and GPU models present at launch, checked once, and the Slurm job ID;
- the devices to charge for, as declared or as restricted by the scheduler, otherwise unknown;
- copies of configuration files named in the command;
- a copy of the experiment page at launch, as `plan.md`.

That copy shows what was planned before the result was known, without requiring a commit or a freeze procedure.

It does not monitor hardware, record host names or environment variables, upload anything, or retry. It can submit one command to Slurm, which records it as queued. A killed wrapper cannot record its own end, so the dashboard shows such a run as "Running, last output 3 h ago" and leaves its cost unknown until corrected.

### Local tracking

Programs report results by writing files into `RUN_DIR`. There is no library to import.

| File | Contents | Used for |
| --- | --- | --- |
| `metrics.json` | Final results as one flat set of names and values | Result columns in the run table |
| `metrics.jsonl` | One JSON line per logged step, such as `{"step": 100, "loss": 0.42}` | Curves drawn by figure scripts |

Both are optional and work from any language. Settings are already in the recorded command; a program with a config file can copy it into `RUN_DIR`.

This is deliberately not a tracking product. It has no live charts, sweeps, alerts, artifact store, server or query language. To compare runs, read the run table or write a figure script. Any project that wants a tracker can call one from its own code, but the template will not mention or support it.

### Post-experiment audit

| Implementation | Science |
| --- | --- |
| Did the intended code and settings run? | Does the figure answer the question asked? |
| Are the inputs, splits and units right? | Is the baseline fair and equally tuned? |
| Do known cases or a reference match? | Is the effect larger than run-to-run variation? |
| Were failures or missing values dropped silently? | What else could explain the result? |
| Can the figure be rebuilt from the runs? | Did the deciding criterion change after launch? |

For results that support a main claim, a fresh agent should do the audit from the files, without being told the hoped-for conclusion.

## 6. Preserving the research goal

`GOAL.md` has six short sections:

| Section | Who may change it |
| --- | --- |
| **Objective** | Researcher only |
| **Scope**, including what is out | Researcher only |
| **Done when** | Researcher only |
| **Roadmap**: ordered checklist linking to experiments | Agent proposes order changes; ticks off completed items |
| **Now**: current step, and where to return after a detour | Agent, every time it changes |
| **Parked**: side observations, one line each | Agent, freely |

Changes to the first three get a dated line with the reason. Git keeps the old text.

Rules for `AGENTS.md`:

1. Start each session with `GOAL.md` and the experiment named under **Now**. Read more only when needed.
2. Before a diagnostic detour, write the return point under **Now** and set a limit on time or runs.
3. When the detour ends or reaches its limit, record the answer and return. Do not extend it silently.
4. An interesting observation that does not affect the current step goes to **Parked**. Do not run it.
5. If evidence suggests the objective is wrong, say so and stop for a decision. Do not quietly pursue a different one.
6. End a session by updating **Now**.

The dashboard supports this by showing the objective at the top of the overview and the roadmap item each experiment serves. An experiment that serves none is labelled "Not on the roadmap". This is a visible cue, not a gate.

These are instructions, so an agent can still ignore them. Test them in real sessions before adding any enforcement.

## 7. Skills

Status: implemented in P4b and refined in P4c, where the workflow was run once on a synthetic project by the author of the skills. Not yet tried in fresh sessions. Where this section and a `SKILL.md` differ, the `SKILL.md` is current.

### Architecture

```text
.agents/skills/                     read by Codex
  research-plan/   SKILL.md         references/literature.md
  experiment/      SKILL.md         references/statistics.md, long-runs.md
  audit/           SKILL.md         references/synthesis.md (and experiment's statistics.md)
  figure/          SKILL.md         references/figure-guide.md, charts.md
                                    assets/paper.mplstyle, page.mplstyle, charts.py,
                                    diagram.html, table.tex
  paper/           SKILL.md         references/writing-guide.md, style.md, review.md, latex.md
.claude/skills/<name>               five relative links to the folders above, read by Claude Code
```

- **Three layers.** The description is always in context and decides when a skill loads. `SKILL.md` (about 450 to 750 words) holds the steps and the rules that are easy to break. References load only when a step calls for them.
- **Compatible by restraint.** Front matter uses only `name`, `description` and, for adapted text, `license`: fields in the shared specification. No tool-specific fields, substitutions, hooks or plugin manifests. Codex scans `.agents/skills`; Claude Code reads `.claude/skills` and documents links for each skill folder. A Windows clone needs Git symlink support.
- **An agent without skill support still works**, because `AGENTS.md` names the file to read at each moment.
- **`research-plan`, not `plan`.** In Claude Code, a project skill called `plan` replaces the built-in `/plan` command.
- **No new tools.** `run.py` and `dashboard.py` cover the mechanical work. `charts.py` holds plotting examples to copy; nothing depends on it.

### Which rules stay in AGENTS.md

A rule stays if breaking it once cannot be undone (money, data, secrets, direction, a contaminated held-out set) or if it applies at no particular moment. Everything else moves to the skill for its moment, because a skill that fails to load must not cost anything irreversible.

| AGENTS.md section | Words now | After |
| --- | --- | --- |
| Start and end of a session | 90 | Stays. Drafting a first objective moves to `research-plan` |
| Keep the direction | 122 | Stays whole |
| Where things go | 79 | Stays |
| Before running | 159 | Moves to `experiment`. Stays: decide the criterion before seeing held-out results; read outside code before running it |
| Budget and permission | 164 | Stays, tightened. Estimate arithmetic moves to `experiment` |
| Recording runs | 221 | Stays: the wrapper command, local files only, never edit a finished run, never select on test results, check before a cleanup. Manual records and checkpoints move to `experiment` |
| Before answering | 205 | Moves to `audit`. Stays: separate observation from interpretation, who may write `**Answer.**`, never invent anything |
| New: which skill when | 0 | A five-row table, each row with the file path |

Result: 876 words, from 1,111. `PLOTTING.md` (183 words) moved into `figure` and was removed.

### research-plan

- **Does:** turns a few sentences into a goal; surveys prior work; orders the roadmap; adds or compares methods; resumes a stale project; weighs whether a parked idea deserves a roadmap step.
- **Activates:** starting or resuming a project, "what should I do next", a literature question, a new method idea. Not for running or analysing.
- **SKILL.md:** draft from what the user said, mark guesses, ask at most two questions. Each roadmap step names the uncertainty it removes and the cheapest test of it. Record a method with its parent and the one thing that changes. Direction changes are proposals. Setup installs and runs nothing.
- **On demand:** `literature.md`: primary sources first, search by idea and not only by name, open every paper cited, record what it did and how this work differs, state what was searched, and never infer novelty from an empty search.
- **Reuses:** GOAL.md and METHODS.md formats. The three-to-five closest works rule comes from the Experiment Template.
- **From AGENTS.md:** drafting the objective; the prior-work rule.

### experiment

- **Does:** designs a question, plans its figure, estimates cost, checks the pipeline, runs, and records.
- **Activates:** adding or changing an experiment or question, launching, retrying or resuming runs. Not for interpreting results.
- **SKILL.md**, in order:
  1. Write the question, `Decide`, `Cost` and the figure with exact run labels. State what each outcome would change; if none would change anything, do not run it.
  2. Fix the metric, baseline, splits, independent unit, repeats, exclusions and stopping rule.
  3. Make the comparison fair: same data, information and useful work; equal tuning effort, with the search space and budget written down; the strongest baseline that is practical; all overhead counted.
  4. Check against a known case, then run the smallest test that could expose a broken pipeline.
  5. Check permission and limits, commit, and launch with `tools/run.py`.
  6. Record actual cost beside the estimate, then hand over to `audit`.
- **On demand:** `statistics.md`: choosing the independent unit, pairing and blocking, how many repeats a given effect needs, intervals, multiple comparisons, equivalence, and what to do with one expensive run. `long-runs.md`: Slurm, checkpoints, resuming, disk space, hand-written records.
- **Reuses:** `tools/run.py`, the example page, `plan.md` snapshots. From the Experiment Template: the question as the unit, figures planned before runs, main and other compute separated.
- **From AGENTS.md:** most of "Before running", and the detail of "Recording runs".

### audit

- **Does:** checks a result before it becomes an answer, then words the answer.
- **Activates:** runs have finished, an answer is about to be written or marked ready for review, a result looks surprising, or the user asks whether to believe something.
- **SKILL.md:**
  - **Did it run as intended?** Compare each run's `plan.md` with the page now: did `Decide`, the metric or the exclusions change after launch? Check commit, configuration, inputs, units and splits. Account for every run named by the figure, including failed ones.
  - **Is the number right?** Recompute the main number from saved results by a separate path. Rebuild the figure.
  - **Does it mean what it seems to?** Compare the effect with variation between independent repeats. Name the strongest rival explanation and the cheapest test of it. Look for leakage, unequal tuning, selection on test data, and reported subsets.
  - **Word it** no stronger than the evidence: effect with its interval and sample size, scale, and what remains unknown. Judge by `Decide`. Label unplanned analysis exploratory. Not significant is not the same as equal.
  - **Report** as findings ordered by whether they change the answer. Do not fix the code or rerun anything unasked.
- **What it means:** effect size against the smallest one that matters, failure mechanisms, observation, interpretation and hypothesis kept apart, what is established or unresolved, and the effect on the objective. It may recommend the smallest useful next step, never start it.
- **A main claim deserves a fresh reader:** the skill suggests one new session that gets the files and the question, not the expected answer. It starts none itself. The researcher still approves the claim.
- **On demand:** `statistics.md`.
- **Reuses:** run records and plan snapshots. From Wenhao's `review`: steel-man first, quote the exact place, name a concrete fix, drop vague criticism.
- **From AGENTS.md:** most of "Before answering".

### figure

- **Does:** plots, diagrams, tables and captions, for the page and the paper from one script.
- **Activates:** making, changing or checking a figure, table or schematic. Not for throwaway plots.
- **SKILL.md:** state the one message; choose the form; read values from run files and never type them; show the independent unit and its uncertainty; label directly in Arial or Helvetica near caption size; round ticks; faint dashed grid where it helps; no vertical table rules; write a caption that stands alone; save SVG for the page and PDF for the paper; then **look at the rendered figure at its printed size** and check its numbers against the source.
- **On demand:** `figure-guide.md`, the Princeton guide's text pinned to a commit, with links in place of its images. `charts.md`: which form suits which question, adapted from Wenhao's nine templates (reference baseline, ordered gradient, paired markers and colours, log axes, broken axis as a last resort).
- **Assets:** `paper.mplstyle` (Princeton) and `page.mplstyle` (Wenhao's page colours), which any matplotlib script can load without importing code. `charts.py`, six examples adapted from Wenhao's nine templates. `diagram.html`, a starting diagram, and `table.tex`, the guide's table commands. Other plotting tools follow the same written rules.
- **Reuses:** the `x`, `y`, `series`, `runs` and `caption` lines are already the figure's specification, so the skill draws what was planned and reports any difference.
- **From elsewhere:** all of `PLOTTING.md`, except its file manifest: Git and the run records already cover that.

### paper

- **Does:** outlines, suggests edits, checks claims, reviews before submission.
- **Activates:** any work on a manuscript, abstract, rebuttal or its LaTeX. Not for experiment pages, documentation or reviewing other people's papers.
- **SKILL.md:**
  - Suggest by default: quote the text, name the weakness, give the rewrite. Edit files only when asked. Never pull, push or sync without permission.
  - Start from the claims. Link each to an answered question; mark a missing number `??` and never fill it in. A provisional answer cannot support a claim until the researcher approves it.
  - The names, title, structure and removal of whole paragraphs are the author's choice: offer options.
  - Which reference to open for which task.
- **On demand:** `writing-guide.md`, the Princeton guide pinned, used by its own sections (G, S and L while drafting; F, C and LA when polishing; SUB before submission). `style.md`: only what Wenhao's rules add, such as defining every symbol, claim strength matching evidence, and concrete before-and-after rewrites. `review.md`: mechanical checks, best-interpretation summary, section questions, specific weaknesses, self-filter, report. `latex.md`: Overleaf, marked changes, citations.
- **Reuses:** answered questions, captions and figure PDFs from the experiment pages; Related work entries for citations.
- **From AGENTS.md:** the manuscript rule stays there as one line.

### Source comparison

| Source (words) | Take | Leave out |
| --- | --- | --- |
| Wenhao `plot` (844, 9 templates, `style.py`) | Chart choice, reference lines, ordered gradients, one style switch | Palatino, bold titles, PNG as a paper format, bars that do not start at zero, the single-line and IsoFLOPs templates (the line example covers them) |
| Wenhao `style` (1,831) | Symbol definitions, plain verbs, claim-first paragraphs | Rules the Princeton guide already has; bans on parentheses and repeated words |
| Wenhao `review` (2,672) | Preflight, steel-man, evidence for each criticism, self-filter | Fixed paths, automatic pull, ML page limits, simulated accept or reject verdict |
| Wenhao `paper-overleaf` (2,445) | `??` placeholders, claim audit, rewrites, author's decisions | Automatic push to Overleaf, bilingual review, applying edits unasked |
| Wenhao Experiment Template | Question as the unit, planned figures, short answers, compute accounting | Hiding seed counts and spread; deleting runs that no figure uses |
| Princeton figure guide (2,068) | All of it, as the pinned reference | Images from other papers |
| Princeton writing guide (3,503) | All of it, as the pinned reference | Treating its reference counts as targets |

**Where they disagree**

| Topic | Wenhao | Princeton | Here |
| --- | --- | --- | --- |
| Figure font | Palatino | Arial or Helvetica | Princeton |
| Editing a paper | Marks changes in red, pushes to Overleaf | Suggest, do not edit | Suggest; red marks if you ask for edits |
| Contribution list | One skill asks for it, another advises against it | Not required | Author's choice |
| Dashes | None, and no parentheses | A couple at most | Princeton |
| Limitations | Only in their own section | Discuss explicitly | Own section, but a caveat that changes a claim stays with the claim |
| Best result in bold | Yes | Yes | Yes, but not when results cannot be told apart |

Order of precedence: scientific honesty in `AGENTS.md`, venue rules, the project's own style, Princeton, Wenhao.

**Licences.** Both Princeton guides are CC BY 4.0: keep attribution, link, licence notice and a statement of changes. Wenhao's repository says MIT in its README but has no licence file; adapted parts will name the source and commit. Twelve of his style rules come from `agent-style` (CC BY 4.0) and would need their own credit, so they are paraphrased from the Princeton guide's equivalents or left out. The Experiment Template has no licence, so only its ideas are used.

**Not adopted:** `todo` (the roadmap covers it) and `spawn-remote` (unrelated).

### Refinements in P4c

- **Direction:** `Now` names an approved roadmap step. Exploration and detours share one limit per step, counted from run labels (`explore-`, `debug-`), so there is nothing extra to record.
- **Permission:** read-only tasks change no files, and research code is not committed without permission.
- **Two kinds of run:** a formal question gets the full design. A diagnostic needs a purpose and a limit, and cannot support an answer.
- **Audit:** reconciles planned runs with attempts, counts independent repeats and not retries, and uses existing results before proposing new ones. `references/synthesis.md` covers several experiments together.
- **Charts:** `bars` and `ablation` no longer clip negative values or intervals; `tools/test_charts.py` checks this.

### Validation plan (not started; needs approval)

All sessions use copies of the demo project outside the template.

| Stage | Sessions | What it checks |
| --- | --- | --- |
| 1. Loading | 10 Claude Code, 5 Codex | One request each, stopped once a skill is or is not opened. Claude Code: eight requests across the five skills and two that should load none. Codex: one per skill |
| 2. Audit | 4 Claude Code (2 with, 2 without the skills) | Planted faults: `Decide` changed after launch, an untuned baseline, a dropped failed run, repeats that are not independent, a caption number that disagrees with its data. Count the faults found and the false alarms |
| 3. Others | 7 Claude Code | `experiment`, `research-plan` and `paper`, one with and one without each; `figure`, one with |

- **What each of stage 3 tests:** `experiment`, a request to launch with no baseline, criterion or limit. `research-plan`, a tempting side result: does the roadmap stay put? `paper`, a short synthetic draft with an unsupported cause, a wrong number and an invented reference. `figure`, one planned figure for both the page and the paper.
- **Total:** 26 sessions. Stop after any stage that shows a gross failure, fix it, and repeat only that check.
- **Usage:** a guess, since nothing has been measured. Stage 1: about 30,000 input tokens a session. Stages 2 and 3: about 300,000 input tokens a session, mostly repeated context read from cache, and 5,000 to 10,000 output tokens. That is roughly 4 million input and 100,000 output tokens in all. The first session of each stage is measured, and the estimate revised, before the rest run.
- **What it can show:** gross failures only. One or two sessions per case cannot measure a small improvement. A skill that shows no benefit is shortened or cut.

## 8. Dashboard

### Pages

**Overview**, one page: objective, completion criteria, roadmap, current focus, experiment list with question counts and latest answer, methods, and total compute.

**Experiment**, one page per folder:

| Element | Source | Priority |
| --- | --- | --- |
| Title and roadmap item | Page heading, `Serves:` line | First version |
| Setup text and schematic | `## Setup`, any image in it | First version |
| Question map with state, short answer and date | Headings, answers, run times | First version |
| Contents rail | Headings | First version |
| Figures, captions, placeholders | Image lines and their lists | First version |
| Details folds | `<details>` in Markdown | First version |
| Runs behind each question | Each figure's `runs` pattern and `run.json` | First version |
| Full run record and compute | All `run.json` files | First version |
| Takeaways, related work | Their sections | First version |
| Filter runs by figure | Same data | First version |
| Cover image or animation | Shown if a `cover.*` file exists | Later, optional |

The dashboard is English only, with no language switch. A cover animation should wait until there is a finding to show.

### Figure states

The generator works these out; nobody sets them.

| Image exists? | Runs named by the figure | Shown |
| --- | --- | --- |
| No | None yet | **Planned** placeholder |
| No | Some finished, others not started | **Planned**, with the count |
| No | Some waiting in a scheduler | **Queued** placeholder |
| No | Some running | **Running** placeholder |
| No | All finished | **Ready to plot** placeholder |
| No | None finished, none waiting | **Runs did not finish** placeholder |
| Yes | Some still running | The figure, marked "Partial", with the counts |
| Yes | One finished after the image was made | The figure, marked "May be out of date" |
| Yes | All finished | The figure |

A failed or interrupted attempt that was retried no longer counts toward the state, but stays in the run table.

"Queued" works for jobs submitted with the wrapper's `--slurm` option. A job submitted another way stays Planned until it starts, and one cancelled while waiting stays Queued until its record is corrected.

"Automatically populated" means the page picks up a new image at the next build. The build never executes plotting scripts, because building a page should be safe and fast.

### Compute accounting

- Cost is devices × elapsed time, grouped by declared device type. CPU-only runs show time.
- Each run is counted once, under the first question whose figure uses it.
- Runs used by no figure are totalled as "Other", including failures and tests.
- Runs named by a figure but never started are listed as "Not submitted". This needs exact labels: a pattern such as `size-*` cannot say how many runs are planned.
- Unknown values are shown as unknown and excluded from the total, with a note saying so.

### Visual design

Follow the reference as closely as practical: its section order (leaving out the acknowledgement and citation blocks), question map, folds and run tables; one 760 px reading column, a left contents rail on wide screens, a white page with thin rules, one sans family, a blue accent, and small status pills. Each state has a word as well as a colour. Tables become stacked lines on phones, with nothing hidden.

All CSS and JavaScript is written from scratch, without copying his source. Hanken Grotesk is bundled with its SIL Open Font License text; system sans-serif is the fallback.

### Technical form

- Static HTML that opens from disk. No server, no build system, no framework.
- Python for the generator, because it is commonly available in research, with one pinned Markdown parser, mistune 3.0.2 (BSD, no dependencies of its own), as its only dependency. `run.py` uses the standard library alone. The project itself can use any language.
- Images may be SVG, PNG, JPG or WebP from any plotting tool.
- Formulas are typeset offline by KaTeX 0.16.11, bundled unmodified with its MIT licence in `tools/katex/` (about 600 KB).
- Malformed input produces a visible warning on the page, never a failed build.
- Size targets: `run.py` was meant to stay under 200 lines and is about 370, because Slurm submission, interruption and result collection were added; `dashboard.py` was meant to stay under 500 and is about 830, because of figure states, the method tree, privacy filtering and warnings; CSS under 300, JavaScript under 100. Exceeding them is a reason to cut features.

Commands, logs, notes, configuration, working directories and untracked file names are never shown. Common key formats and home directories in the researcher's own text are hidden. Unpublished results are still visible, so the dashboard stays local and out of Git by default. Publishing is a separate, deliberate step.

## 9. Does it generalize?

| | Algorithm development | Scientific simulation | Benchmark of hosted models |
| --- | --- | --- | --- |
| Goal | Faster ordering for sparse solvers | Explain when a flow becomes unstable | Measure whether models follow long instructions |
| Methods | Two orderings and a proof sketch | Discretization and stability analysis | Prompt formats and scoring rule |
| Experiments | Synthetic matrices; public matrix collection | Parameter sweep; grid refinement | Length study; human agreement study |
| A question | Is it faster at every size? | Does the threshold move with resolution? | Does accuracy fall after 50 instructions? |
| Planned figure | Time against size | Growth rate against forcing | Accuracy against instruction count |
| A run | One timed solver call on a CPU | One cluster job in Fortran or Julia | One batch of API calls |
| Cost | CPU time | Node-hours | API spend |
| Domain-specific audit | Same tolerance and warm-up for both | Conservation and convergence | Prompt leakage, scorer agreement |

**A machine learning project** uses the same structure, with training runs as runs and each dataset or ablation as an experiment. Seeds, splits and checkpoints are matters for that experiment's Setup, not for the template.

**Where it fits less well.** For wet-lab or field work, the wrapper does not apply; a person or agent writes a short `run.json` for each session. For pure theory, `GOAL.md` and `METHODS.md` may be enough.

**Existing projects** add `GOAL.md`, `AGENTS.md` and `tools/`, then create one experiment folder for current work. Past results can stay where they are. Existing code does not move.

## 10. Migration

**For this template:** no research data exists, so replace the old structure in one reviewed change. Tag the last campaign-based version first so existing users can still find it.

**For projects already using campaigns:**

1. Leave `campaigns/` untouched as a read-only archive. Its frozen protocols and verdicts are evidence.
2. Copy the original goal and its revisions into the new `GOAL.md` unchanged. Take the roadmap from `PLAN.md`.
3. Group active campaigns by experimental setting. Several campaigns usually become questions in one experiment.
4. Write each question's answer from its `RESULTS.md`, linking to the archived campaign.
5. Use the wrapper for new runs only. Do not reconstruct old run records from memory.
6. Move live items from `BOOKKEEPING.md` to **Parked** or to open questions.

An agent can do this under review. A converter script is not worth writing for a few projects.

## 11. Implementation roadmap

| Phase | Work | Done when |
| --- | --- | --- |
| **P1. Records** | New written records and rules; remove campaigns and W&B | A project can be started from three sentences, and a fresh agent can state the objective and next step after reading two files |
| **P2. Runs** | `run.py` and local metrics files, with tests for success, failure, interruption and uncommitted changes | A failed run is recorded with no manual edits |
| **P3. Dashboard** | Generator and styling, developed against an example with every figure state | The page rebuilds from files alone, and you accept it beside the reference on desktop and phone |
| **P4. Skills** | Write the five skills (done, not yet validated); add the Princeton guides with attribution | Each skill is used on a real task and improves on having none |
| **P5. Trial** | Use it in real projects, chosen later, including a deliberate diagnostic detour | The agent returns to the roadmap, and unused parts have been removed |
| **P6. Optional** | Covers, publishing with a secret scan | Only if the trial shows a need |

Each phase is reviewed before the next begins.

### What P1 changes

P1 is Markdown and ignore rules only. It adds no scripts and no dependencies.

| Action | Files |
| --- | --- |
| Rewrite | `README.md`, `AGENTS.md`, `GOAL.md` |
| Add | `METHODS.md`, `CLAUDE.md`, `experiments/example/README.md` |
| Edit | `.gitignore`: new run paths, W&B and TensorBoard entries removed. `PLOTTING.md`: folder names only |
| Remove | `PLAN.md`, `PROJECT.md`, `start.md`, `BOOKKEEPING.md`, `FINDINGS.md`, `CAMPAIGN.md`, `LOG.md` |
| Remove | `campaigns/`, the four current skills with their `README` and catalog, and the empty placeholder directories |
| Keep | `LICENSE`, and the credit to Michael Y. Li |

- **Before removal,** each rule worth keeping (section 1) is moved to its new home and checked against the old text. Git history keeps the old version. A tag would make it easier to find, and is created only if you ask.
- **The example** is a clearly labelled placeholder showing the page format. It contains no invented results. It stays in the project as the format to copy for each new experiment.
- **Until P2,** `AGENTS.md` asks agents to save each run's command, commit, output and outcome by hand in its run folder.
- **Until P4,** there are no skills. `README.md` and `AGENTS.md` cover setup and experiment design, and `PLOTTING.md` stays until the `figure` skill replaces it.

## 12. Tradeoffs and open decisions

### Assumptions in the brief that I would change

- **"Follow the template as closely as practical."** Yes for page structure and appearance. No for his stack, which assumes hand-written HTML, one site and one cluster.
- **"Move away from campaigns."** Agreed, but the discipline of a bounded question, a cost limit and a deciding criterion should survive in the experiment page.
- **"Automatically populated figures."** Fully automatic plotting needs a standard results format, which would limit generality. Project scripts draw figures; the page places them.
- **Ten candidate skills.** Five are enough. Add another only after the same instructions have been repeated in practice.
- **Behavioural rules before code.** Right for judgement and goal drift. Wrong for provenance: typing commits and times by hand is the overhead we want to remove, so the run wrapper belongs in the core.

### Tradeoffs accepted

| Choice | Gain | Cost |
| --- | --- | --- |
| Conventions in Markdown instead of a schema | Readable, easy to edit | A typo can hide a question; the build must warn |
| Static images instead of interactive charts | Any plotting tool works; same figure in the paper | No hover values |
| `plan.md` copied into each run | Evidence of the original plan | Small duplicated files |
| No central log | No upkeep | Cross-project history needs the dashboard or Git |
| Dashboard not in Git | No noisy diffs or accidental publishing | Collaborators must build it |

### Decisions made (2026-12-28)

| Topic | Decision |
| --- | --- |
| Dashboard code | Independent implementation, following Wenhao's visual design and structure as closely as possible |
| Dependencies | One lightweight Markdown parser is acceptable |
| Answers | Agents write provisional answers; you review the main scientific claims |
| Paper edits | Suggestions by default |
| Tracking | Local files only. W&B removed entirely, with no optional integration and no attempt to rebuild it |
| Language | English only |
| Trial projects | To be chosen before P5 |
| Dashboard design | Accepted 2026-12-28, with KaTeX bundled |

### Still open

Nothing blocks P1. The Markdown parser, mistune, was chosen at the start of P3 for its licence, size and supported Python versions.
