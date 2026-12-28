---
name: audit
description: Check, analyse and interpret research results. Use when experiment runs have finished, before writing an answer or marking one ready for review, when combining results across experiments, when a result looks surprising or too good, or when asked what a result means or whether to believe it. Not for code review without results, or for reviewing manuscripts.
---

# Audit and analysis

Find out whether the result is right, then what it means. A minor question may need only steps 1, 2 and 6; a main claim needs all of them. Do not fix code or launch anything unless asked. If you were only asked a question, report and change no files.

## 1. Reconcile the plan with the runs

- Compare each run's `plan.md` with the page now (`diff`). If **Decide**, the metric, exclusions or baseline changed after launch, judge by the original first. Date the change, and call anything decided by the new wording exploratory.
- List every planned run and every attempt: finished, failed, retried, excluded, never started. Give the reason for each one not used, and ask whether the missing ones could differ from the rest.
- Count n in independent units, not run folders. A retry or resume (`retry_of`) is another attempt at the same repeat. Look at what differs: seed, data or subject. A retry of a run that had *finished* needs an explanation.
- Check commit, uncommitted changes, configuration, inputs, units and splits against the page.

## 2. Check the number

Recompute the main number from saved results by a different route from the plotting code, and rebuild the figure. Look at individual cases, not only the mean. Could someone reproduce it from what is recorded?

## 3. Check the comparison

Same data, information and useful work? Similar tuning effort? Baseline at its known strength? All overhead counted? Any leakage, selection on test data, or reported subset? Flaws that favour the new method matter most.

## 4. Analyse what already exists

Get what you can from saved results before suggesting a new run.

- **Size and certainty:** the effect in its natural unit, with an interval and n, against both the variation between repeats and the smallest effect that would matter. Methods: [statistics.md](../experiment/references/statistics.md).
- **Where it holds:** which cases, sizes or conditions gain, and which lose? Label patterns found this way exploratory.
- **Related experiments:** does this agree with other results on the same method or question? If there are any, read [synthesis.md](references/synthesis.md).

## 5. Explain it

- Give the strongest rival explanation and what would separate it from yours. Usual rivals: a bug, tuning, extra compute, an easier subset, chance.
- For a failure or conflict, name the suspected mechanism, the evidence for it, and what else would be true if it were right. Then check that in existing results. Separate "the idea is wrong" from "this setting did not test it".
- A cause needs an intervention that isolates it. Until then it is a hypothesis.

## 6. Write it up

The answer is one or two sentences, judged by **Decide** and no stronger than the evidence. A caveat that changes it belongs in it. In Details, keep apart what was **observed**, its **interpretation**, and **hypotheses** still untested, and account for the runs. `AGENTS.md` says who may write `**Answer.**`.

Then tell the researcher:

1. Problems found, those that change the answer first, each with its location and a specific fix.
2. What is established and at what scale, what conflicts, and what is unresolved.
3. What it means for the objective: supports it, weakens it, or does not bear on it.
4. The smallest useful next step within the current roadmap step, if existing results cannot settle the matter. "Stop here" is a valid recommendation. Never start it yourself.

Say exactly what a check showed: the environment works, the pipeline runs, or the baseline is reproduced. A main claim also needs adequate controls and independent replication; suggest that one fresh session check it, without being told the expected answer.
