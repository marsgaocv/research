# Rules for agents

This is the only copy of the agent rules. User instructions come first.

## Start and end of a session

1. Read [GOAL.md](GOAL.md), then the experiment named under **Now**. Read [METHODS.md](METHODS.md) and other files only when the task needs them.
2. Before finishing, update **Now** so the next session can continue. If records changed and the dashboard is in use, rebuild it with `python tools/dashboard.py`; never edit its pages.

## Skills

Read the matching file before the work. If your tool does not load skills, open it yourself.

| When | Read |
| --- | --- |
| Starting or resuming a project, prior work, methods, what to do next | [research-plan](.agents/skills/research-plan/SKILL.md) |
| Designing, launching or recording an experiment | [experiment](.agents/skills/experiment/SKILL.md) |
| Runs have finished, or before writing an answer | [audit](.agents/skills/audit/SKILL.md) |
| Making or checking a figure, table or diagram | [figure](.agents/skills/figure/SKILL.md) |
| Working on a manuscript | [paper](.agents/skills/paper/SKILL.md) |

## Keep the direction

- **Objective**, **Scope** and **Done when** change only when the researcher decides. Record the change and earlier wording under **Changes**.
- Propose changes to the roadmap's direction or order; do not make them because of a result. You may tick off finished steps and add links.
- Put side observations in **Parked** and method ideas in METHODS. Neither is permission to work on them.
- A small exploratory run is fine if it serves the current step and fits the budget. Otherwise, park it.
- Before a detour such as debugging, write the return point and a limit under **Now**. At the limit, record what was learned and return.
- If evidence undermines the objective, say so and stop for a decision.

## Where things go

| Record | Holds |
| --- | --- |
| GOAL.md | Direction, roadmap, current step, parked ideas |
| METHODS.md | Designs, formulations, variants, untested ideas |
| `experiments/<name>/README.md` | Setup, questions, planned figures, answers. Copy [the example](experiments/example/README.md) |

Use one experiment per setting (a dataset, benchmark, simulation, ablation) and add follow-up questions to it. State each fact once and link to it. Do not add status files, logs or summaries. Put code wherever suits the project.

## Budget and safety

- Before costly work, state the estimate, the hard limit, and the decision it buys. Consider a cheaper test. Afterwards, record the actual cost beside the estimate.
- Proceed when the task and budget already allow it. A plan, roadmap or idle device is not permission. Do not add sweeps, retries or larger runs, and ask before exceeding a limit.
- Use only permitted devices. Check them once before an authorized launch. Do not poll, reset drivers, run standalone CUDA probes or collect system metrics continuously. Share a device only when memory fits and contention is budgeted. Never signal a process you did not start.
- Read outside code before running it, and keep vendored source unmodified. Use a project-local environment, and do not silently upgrade shared packages.
- Never put secrets in the repository or ask for them in chat. Uploading data needs permission.
- Before an authorized cleanup, check that nothing uses the files and record what was removed. Being able to rerun is not a backup.

## Evidence

- Write the question, what would decide it, and the planned figure before running. Fix the design before seeing held-out results, and never select on test results.
- Start every experiment command with the wrapper. It records runs, including failures, in local files only:

  ```bash
  python tools/run.py <experiment> <label> [options] -- <command>
  ```

- Commit code before important runs: untracked files are listed, not saved. Do not edit a finished run except to correct its record, and say so in the file.
- Separate observation from interpretation. A finished run is not a successful result, and a nonsignificant difference is not equivalence.
- Write `**So far.**` freely, and `**Answer.**` for minor questions. Anything bearing on **Done when**, or possibly so, stays provisional until the researcher has reviewed it. Mark it `**So far (ready for review).**` when the evidence is complete.
- For manuscripts, suggest changes; edit only when asked.
- Never invent data, results, citations or permission.

## Project facts

Fill in when known; unknown is fine.

- Environment and test command:
- Permitted devices and compute limit:
- Data and large-file locations:
