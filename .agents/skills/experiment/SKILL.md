---
name: experiment
description: Design, launch and record research experiments. Use when adding or changing an experiment or research question, planning its figure, baseline, repeats or cost, checking a pipeline, or launching, retrying or resuming runs. Not for interpreting finished results or for ordinary software tests.
---

# Experiment

Each experiment has one page, `experiments/<name>/README.md`, holding its questions and pilots; copy the format from `experiments/example/README.md`. Add a question to an existing experiment if the setting is the same. Budget, permission and direction rules are in `AGENTS.md`.

## Run one pilot at a time

A pilot addresses one research decision: is the data right, why did it fail, does this change help, does the claim hold?

1. Before running, add its heading and a sentence on why: what you want to know, and when you will stop. Change what the decision needs and keep the rest fixed.
2. Run within the step's budget, with labels that start with its number, such as `p07-base-s1`.
3. Add **Found.** in one or two sentences: what was compared, what happened, and what it changes. Include negative results; leave detail in the runs. If the result bears on which version of a method to use, update **Versions in use** under Setup, marked `(proposed)`. Update **Now**, with the budget used from the run records. Stop for analysis unless more pilots were authorized.

A pilot meant to support an answer also needs a **formal question**: steps 1 to 6 below. If another pilot turns up something worth claiming, write the question then, and test it with new repeats or data.

## 1. Write the question and its figure first

- **Question:** one thing that could turn out either way, serving the step named under **Now**.
- **`Decide:`** the result that would mean yes, no, or cannot tell, with the smallest effect that would matter.
- **Figure:** the `x`, `y`, `series`, `runs` and `caption` lines, with exact run labels. If one number settles it, plan a table instead and name its runs on a `Runs:` line. If you cannot say what would be plotted or tabulated, the question is not ready. The first figure usually compares the main setups with the baseline; each later one makes one point.
- **What each outcome would change.** If nothing would change, do not run it.

## 2. Fix the design before seeing held-out results

Metric and direction, baseline, splits, independent unit, repeats, exclusions, checkpoint selection and stopping rule. For repeats, intervals or many comparisons, read [statistics.md](references/statistics.md).

## 3. Make the comparison fair

- Same data, information and useful work. Change one thing, or say what is confounded.
- Equal tuning effort. Write down the search space and budget for the baseline as well as the new method.
- Use the strongest practical baseline, checked against its published or known result.
- **Use the current version of every method, yours included.** Before fixing the design, check **Versions in use** on every experiment involved against the pilots after its **Reviewed through** mark, or all pilots if there is none, then move the mark. Update every method on equal terms. Write any departure, and its reason, in the question.
- A version chosen to isolate one factor, such as a shared backbone, is a **control**. Name it as that version in labels, figures and conclusions; it does not stand for the method. If the question is which method is better, compare the versions in use and run the control beside them.
- Across benchmarks, say whether each method is one **fixed algorithm**, even if trained separately on each, or a **variant selected per benchmark**, and give every method the same freedom to select. Selected variants show what the family can reach with selection, not that one algorithm works everywhere.
- Count all overhead. Keep training, inference and preprocessing claims separate. Qualify timings from shared machines.
- Check data provenance, licence and leakage. Pin code, data and model versions.

## 4. Find the smallest informative run

1. Check a new implementation against a reference or a case with a known answer before optimizing it. After a precision or backend change, test that results still match.
2. Run the smallest check that could expose a broken pipeline. It shows that the pipeline works, not that the method does.
3. Choose the cheapest design that could still settle **Decide**. Prefer a smaller problem with enough repeats to a large one that cannot be repeated, unless scale is the question.

Do not scale up to hide a failure or chase a positive result.

## 5. Launch

1. Write **`Cost:`** on the page: device-hours = devices × hours × repeats, including checks, evaluation, failures and retries; the basis for it; the hard limit. Record checks and tuning too: the cost of an answer is more than its final runs.
2. Confirm that the task and budget allow it. Otherwise ask.
3. Ask to commit the code if it has changed; do not commit without permission. Then use the wrapper (`--help` lists its options):

   ```bash
   python tools/run.py <experiment> <label> -- <command>
   ```

   Choose labels that say which pilot it is, what was run and which repeat, such as `p07-base-s3`: the figure finds runs by label, and exact labels let missing runs show. Add `--devices` when the wrapper cannot tell what was used.

For Slurm, long or resumable runs, checkpoints or work done without a command, read [long-runs.md](references/long-runs.md).

## 6. Finish

Write the actual cost beside the estimate. Keep failed runs. Use `--retry-of` for a new attempt at a failed or stopped run, never for an independent repeat. Change the plan openly, with a date and the earlier wording, if the design changed. Later questions build on the settled setup. Use the `audit` skill before writing an answer.
