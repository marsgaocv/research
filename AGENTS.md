# Rules for agents

This is the only copy of the agent rules. User instructions come first.

## Start and end of a session

1. Read [GOAL.md](GOAL.md), then the experiment named under **Now**. Read [METHODS.md](METHODS.md) and other files only when the task needs them.
2. Before finishing, update **Now** so the next session can continue. If records changed and the dashboard is in use, rebuild it with `python tools/dashboard.py`; never edit its pages.

If the objective is still TODO, draft it from the user's few sentences or existing material. Mark guesses as guesses, ask at most two questions at a time, and leave the rest unknown. Setup needs no installs, literature review or experiments.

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

## Before running

- Write the question, what would decide it, and the planned figure first. Fix the metric, baseline, splits, independent unit, repeats and stopping rule before seeing held-out results.
- Check primary prior work. Name the parent of an incremental change. Failing to find earlier work does not prove novelty.
- Check data provenance, licence, access and leakage. Pin versions of code, data and models. Read outside code before running it, and keep vendored source unmodified. Use a project-local environment, and do not silently upgrade shared packages.
- Check a new implementation against a reference or known case before optimizing it. State precision or backend changes and test that results still match.
- Compare fairly: equal useful work, equal tuning effort, all overhead counted. Keep training, inference and preprocessing claims separate. Qualify timings from shared machines.
- Try the smallest check that could expose a broken pipeline. Do not scale up to hide a failure or chase a positive result.

## Budget and permission

- Before costly work, state the estimate and its basis, the hard limit, and the decision it buys. Consider a cheaper test that would decide as well. Device-hours are devices × hours × repeats, including checks, evaluation, failures and retries. Afterwards, record the actual cost beside the original estimate.
- Proceed when the task and budget already allow it. A plan, roadmap or idle device is not permission. Do not add sweeps, retries or larger runs, and ask before exceeding a limit.
- Use only permitted devices. Check them once before an authorized launch; if the check fails, availability is unknown. The wrapper's own hardware record is separate and needs no action. Do not poll, reset drivers, run standalone CUDA probes or collect system metrics continuously.
- Sharing a device is fine when memory fits and contention is budgeted. Never signal a process you did not start.
- Never put secrets in the repository or ask for them in chat. Uploading data needs permission.

## Recording runs

Track runs in local files only. Start every experiment command with the wrapper, which records failures too:

```bash
python tools/run.py <experiment> <label> [options] -- <command>
```

`python tools/run.py --help` lists the options, including Slurm. A figure's `runs` line matches the label, so choose labels that say what was run. Declare `--devices` when the wrapper cannot tell what was used. Use `--retry-of` when repeating a failed run.

Commit code before important runs: untracked files are listed, not saved. For work not started by a command, write a short `run.json` by hand with `null` for anything unknown, never zero or a guess. If a run died without recording its end, set its `status` to `interrupted` and explain in `note`.

Do not edit a finished run except to correct its record, and say so in the file. Fix the checkpoint selection rule in advance, and never select on test results. Keep the latest resumable checkpoint (with optimizer, random state and data position) and the best development one. Write a new checkpoint completely before removing the old, and allow disk space for both. For large files stored elsewhere, record the location and hash.

Before an authorized cleanup, check that nothing uses the files and record what was removed, its hash and why. Keep scores, logs and plans. Being able to rerun is not a backup.

## Before answering

- **Implementation:** did the intended code and settings run? Are inputs, splits and units right? Were failures or missing values dropped? Can the figure be rebuilt from the runs?
- **Science:** is the baseline fair? Is the effect larger than variation between independent repeats? A main claim needs adequate controls and independent replication. What else could explain it? What might we be missing?
- Separate observation from interpretation. A finished run is not a successful result, and a nonsignificant difference is not equivalence.
- Judge by the **Decide** line. Keep the original if it changes, date the change, and label unplanned analysis as exploratory.
- State whether the evidence settles the question or only points toward an answer, and at what scale. Report negative results as plainly as positive ones.
- Say exactly what a check showed: the environment works, the pipeline runs, or the baseline is reproduced.
- Write `**So far.**` freely, and `**Answer.**` for minor questions. Anything bearing on **Done when**, or possibly so, stays provisional until the researcher has reviewed it. Mark it `**So far (ready for review).**` when the evidence is complete.

Follow [PLOTTING.md](PLOTTING.md) for figures. For manuscripts, suggest changes; edit only when asked. Never invent data, results, citations or permission.

## Project facts

Fill in when known; unknown is fine.

- Environment and test command:
- Permitted devices and compute limit:
- Data and large-file locations:
