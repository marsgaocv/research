---
name: experiment
description: Design, launch and record research experiments. Use when adding or changing an experiment or research question, planning its figure, baseline, repeats or cost, checking a pipeline, or launching, retrying or resuming runs. Not for interpreting finished results or for ordinary software tests.
---

# Experiment

The question is the unit of work. Its page is `experiments/<name>/README.md`; copy the format from `experiments/example/README.md`. Add a question to an existing experiment if the setting is the same. Budget and permission rules are in `AGENTS.md`.

## 1. Write the question and its figure first

- **Question:** one thing that could turn out either way, serving the current roadmap step.
- **`Decide:`** the result that would mean yes, no, or cannot tell, with the smallest effect that would matter.
- **Figure:** the `x`, `y`, `series`, `runs` and `caption` lines, with exact run labels. If you cannot draw the axes, the question is not ready. The first figure usually compares the main setups with the baseline; each later one makes one point.
- **What each outcome would change.** If nothing would change, do not run it.

## 2. Fix the design before seeing held-out results

Metric and direction, baseline, splits, independent unit, repeats, exclusions, checkpoint selection and stopping rule. For repeats, intervals or many comparisons, read [statistics.md](references/statistics.md).

## 3. Make the comparison fair

- Same data, information and useful work. Change one thing, or say what is confounded.
- Equal tuning effort. Write down the search space and budget for the baseline as well as the new method.
- Use the strongest practical baseline, checked against its published or known result.
- Count all overhead. Keep training, inference and preprocessing claims separate. Qualify timings from shared machines.
- Check data provenance, licence and leakage. Pin code, data and model versions.

## 4. Find the smallest informative run

1. Check a new implementation against a reference or a case with a known answer before optimizing it. After a precision or backend change, test that results still match.
2. Run the smallest check that could expose a broken pipeline. It shows that the pipeline works, not that the method does.
3. Choose the cheapest design that could still settle **Decide**. Prefer a smaller problem with enough repeats to a large one that cannot be repeated, unless scale is the question.

Do not scale up to hide a failure or chase a positive result.

## 5. Launch

1. Write **`Cost:`** on the page: device-hours = devices × hours × repeats, including checks, evaluation, failures and retries; the basis for it; the hard limit.
2. Confirm that the task and budget allow it. Otherwise ask.
3. Commit the code, then use the wrapper (`--help` lists its options):

   ```bash
   python tools/run.py <experiment> <label> -- <command>
   ```

   Choose labels that say what was run, since the figure finds runs by label. Add `--devices` when the wrapper cannot tell what was used.

For Slurm, long or resumable runs, checkpoints or work done without a command, read [long-runs.md](references/long-runs.md).

## 6. Finish

Write the actual cost beside the estimate. Keep failed runs. Use `--retry-of` for a repeat, and change the plan openly, with a date, if the design changed. Later questions build on the settled setup. Use the `audit` skill before writing an answer.
