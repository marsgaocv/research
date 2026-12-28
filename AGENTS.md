# Rules for agents

This is the only copy of the agent rules. User instructions come first.

## Start and end of a session

1. Read [GOAL.md](GOAL.md), then the experiment named under **Now**. Read [METHODS.md](METHODS.md) and other files only when the task needs them.
2. If the task was to read, explain, review or answer a question, change no files. Report what you would update instead.
3. Otherwise, before finishing, update **Now** so the next session can continue. If records changed and the dashboard is in use, rebuild it with `python tools/dashboard.py`; never edit its pages.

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

- **Objective**, **Scope**, **Done when** and the roadmap's steps and order change only when the researcher decides, never because of a result. Record a change to the first three, with the earlier wording, under **Changes**. You may add links, and tick off a step once the researcher has reviewed its main answers.
- **Now** names one step from the approved roadmap, in its own words. Work that fits no step waits for approval. Until there is an approved roadmap, only setup is allowed.
- Put side observations in **Parked** and method ideas in METHODS. Neither is permission to work on them.
- Exploratory runs and detours are fine if they serve the current step. All of them together share one limit per step, written under **Now**; without one, it is three runs. Label them `explore-...` or `debug-...`, so that the run folders are the count. Failures and retries count. At the limit, record what was learned and ask.
- Before a detour, write the return point under **Now**. Rewording or splitting a step does not reset its limit.
- If evidence undermines the objective, say so and stop for a decision.

## Where things go

| Record | Holds |
| --- | --- |
| GOAL.md | Direction, roadmap, current step, parked ideas |
| METHODS.md | Designs, formulations, variants, untested ideas |
| `experiments/<name>/README.md` | Setup, questions, planned figures, answers, interpretation. Copy [the example](experiments/example/README.md) |

Use one experiment per setting (a dataset, benchmark, simulation, ablation) and add follow-up questions to it. State each fact once and link to it. Do not add status files, logs or summaries. Put code wherever suits the project.

## Budget and safety

- Before costly work, state the estimate, the hard limit, and the decision it buys. Consider a cheaper test. Afterwards, record the actual cost beside the estimate.
- Proceed when the task and budget already allow it. A plan, roadmap or idle device is not permission. Do not add sweeps, retries or larger runs, and ask before exceeding a limit.
- Use only permitted devices. Check them once before an authorized launch. Do not poll, reset drivers, run standalone device probes or collect system metrics continuously. Share a device only when memory fits and contention is budgeted. Never signal a process you did not start.
- Read outside code before running it, and keep vendored source unmodified. Use a project-local environment, and do not silently upgrade shared packages.
- Never put secrets in the repository or ask for them in chat. Uploading data needs permission.
- Before an authorized cleanup, check that nothing uses the files and record what was removed. Being able to rerun is not a backup.

## Evidence

- Before a run meant to support an answer, write the question, what would decide it, and the planned figure or table. Fix the design before seeing held-out results, and never select on test results. Diagnostics and exploration need only a purpose and a limit, and cannot support an answer on their own.
- Start every experiment command with the wrapper. It records runs, including failures, in local files only. Within authorized work, tests and checks that take seconds do not need it.

  ```bash
  python tools/run.py <experiment> <label> [options] -- <command>
  ```

- Checking or analysing results uses saved files. Recomputing metrics, statistics or figures from them is fine. Executing an experiment again (a solver, training, inference, a benchmark) needs existing authorization, whatever it costs and wherever the output goes. Quick diagnostics are fine inside an experiment you are already authorized to run.
- Do not commit code without permission. Before important runs, ask for a commit. Without one, the wrapper still saves changes to tracked files; add `--config FILE` to save a new one. Do not edit a finished run except to correct its record, and say so in the file.
- Separate observation from interpretation. A finished run is not a successful result, and a nonsignificant difference is not equivalence.
- Write `**So far.**` freely, and `**Answer.**` for minor questions. Anything bearing on **Done when**, or possibly so, stays provisional until the researcher has reviewed it. Mark it `**So far (ready for review).**` when the evidence is complete.
- For manuscripts, suggest changes; edit only when asked.
- Never invent data, results, citations or permission.

## Project facts

Fill in when known; unknown is fine.

- Environment and test command:
- Permitted devices and compute limit:
- Data and large-file locations:
