---
name: audit
description: Check and interpret research results. Use when experiment runs have finished, before writing an answer or marking one ready for review, when a result looks surprising or too good, or when asked what a result means or whether to believe it. Not for code review without results, or for reviewing manuscripts.
---

# Audit and analysis

Find out whether the result is right, then what it means. Scale the effort to the claim: a minor question may need a few minutes, a main claim needs every step. Do not fix code, rerun or launch anything unless asked.

## 1. Did the intended experiment run?

- Compare each run's `plan.md` with the page now. Did **Decide**, the metric, the exclusions or the baseline change after launch? If so, keep the original, date the change, and call the new analysis exploratory.
- Check the commit, uncommitted changes, configuration, inputs, units and splits against what the page says.
- Account for every run that matches the figure's `runs`, including failed, interrupted and excluded ones. Could the missing runs differ from the rest?

## 2. Is the number right?

- Recompute the main number from saved results by a different route from the plotting code. Rebuild the figure and compare it with the text.
- Look at raw outputs or individual cases, not only the mean.
- Can someone else reproduce it from the commit, data version and command recorded?

## 3. Is the comparison fair?

Same data, information and useful work? Similar tuning effort? Baseline at its known strength? All overhead counted? Any leakage, selection on test data, or reported subset? A flaw that favours the new method matters most.

## 4. How large and how certain is it?

- State the effect in its natural unit, with an interval, n and the independent unit. For the choice of method, read [statistics.md](../experiment/references/statistics.md).
- Compare it with the variation between independent repeats, and with the smallest effect that would matter in practice. Report both answers.
- Look at where it holds: which cases, sizes or conditions gain, which lose. Label patterns found this way exploratory.

## 5. Why might it have happened?

- Give the strongest rival explanation and the cheapest observation that would separate it from yours. Usual rivals: a bug, tuning, extra compute, an easier subset, chance.
- For a failure, name the mechanism you suspect, the evidence for it, and what else would be true if it were right. Separate "the idea is wrong" from "this implementation or setting did not test it".
- A cause needs an ablation or intervention that isolates it. Otherwise it is a hypothesis.

## 6. Write it up

Keep three things apart, on the experiment page:

- **Observed:** the numbers, with uncertainty and scale.
- **Interpretation:** what they support, judged by **Decide**.
- **Hypothesis:** what might explain them, still untested.

The answer is one or two sentences and no stronger than the evidence. A caveat that changes it belongs in it; the rest goes in Details. Report negative and unclear results as plainly as positive ones. `AGENTS.md` says who may write `**Answer.**`.

Then tell the researcher:

1. Problems found, those that change the answer first, each with its exact location and a specific fix.
2. What is established, at what scale, and what is still unresolved.
3. What it means for the objective: supports it, weakens it, or does not bear on it. If it undermines the objective, say so and stop for a decision.
4. The smallest useful next step, if there is one, with what it would settle. "Stop here" is a valid recommendation. It is a suggestion, not a launch or a roadmap change.

Say exactly what a check showed: the environment works, the pipeline runs, or the baseline is reproduced. A main claim needs adequate controls and independent replication. Suggest that one fresh session check it, given the files and the question but not the expected answer.
