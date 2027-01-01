---
name: audit
description: Check, analyse and interpret research results. Use when experiment runs have finished, before writing an answer or marking one ready for review, when combining results across experiments, when a result looks surprising or too good, or when asked what a result means or whether to believe it. Not for code review without results, or for reviewing manuscripts.
---

# Audit and analysis

Find out whether the result is right, then what it means. A minor question may need only steps 1, 2 and 6; a main claim needs all of them.

**An audit is read-only by default.** Report; change files only if the task includes writing up. Do not fix code.

| Free: from saved results | Needs existing authorization, whatever it costs |
| --- | --- |
| Recompute metrics, statistics and intervals; redraw figures to a temporary folder; read code, logs and plans | Execute a solver, training, inference or benchmark again, even to confirm a saved number or into a temporary folder |

If only a new execution could settle something, say so, and give its cost. Being asked to check results is not authorization to run them again.

## 1. Reconcile the plan with the runs, before any analysis

- Compare the question in each run's `plan.md` with the same question on the page now. The rest of the page grows with each pilot. If **Decide**, the metric, exclusions or baseline changed after launch, judge by the original first. Date the change, and call anything decided by the new wording exploratory.
- Compare the exact labels planned in each figure's `runs` line with the run folders. List every one: finished, failed, retried, resumed, excluded, missing. Give the reason for each one not used, and ask whether the missing ones could differ from the rest.
- Count n in independent units, not run folders. A retry or resume (`retry_of`) is another attempt at the same repeat. Look at what differs: seed, data or subject. A retry of a run that had *finished* needs an explanation.
- Check commit, uncommitted changes, configuration, inputs, units and splits against the page.

## 2. Check the number

Recompute the main number from saved results by a different route from the plotting code, and check the figure against it. Look at individual cases, not only the mean. Does the record hold what someone would need to reproduce it?

## 3. Check the comparison

- **Development or validation?** For each result, say whether its data, seeds, systems or setting helped to design, tune or select the method. If so, it is development evidence: it shows that the method does what it was built to do, and cannot establish generalization. Only results that played no part can, and once used to revise the method they become development evidence too.
- Same data, information and useful work? Similar tuning effort? Baseline at its known strength? All overhead counted? Any leakage, selection on test data, or reported subset? Report flaws in either direction: a weak baseline flatters the new method, and an outdated version of the new method undersells it.
- **Which version ran?** Compare each method with **Versions in use** in the run's `plan.md`. List every difference, and whether the question gave a reason.

## 4. Analyse what already exists

Get what you can from saved results before suggesting a new run.

- **Size and certainty:** the effect in its natural unit, with an interval and n, against both the variation between repeats and the smallest effect that would matter. Methods: [statistics.md](../experiment/references/statistics.md).
- **Where it holds:** which cases, sizes or conditions gain, and which lose? Label patterns found this way exploratory.
- **Related experiments:** does this agree with other results on the same method or question? If there are any, or a project question in `GOAL.md` links to this one, read [synthesis.md](references/synthesis.md).

## 5. Explain it

- Give the strongest rival explanation and what would separate it from yours. Usual rivals: a bug, tuning, extra compute, an easier subset, chance.
- For a failure or conflict, name the suspected mechanism, the evidence for it, and what else would be true if it were right. Then check that in existing results. Separate "the idea is wrong" from "this setting did not test it".
- A cause needs an intervention that isolates it. Until then it is a hypothesis.

## 6. Write it up

The answer is one or two sentences, judged by **Decide** and no stronger than the evidence. A caveat that changes it belongs in it. If a method was not run at its version in use, or its variant was selected per benchmark, say so in the first sentence, and wherever the result is repeated, including titles and `GOAL.md`. In Details, keep apart what was **observed**, its **interpretation**, and **hypotheses** still untested, and account for the runs. `AGENTS.md` says who may write `**Answer.**`.

Then tell the researcher:

1. Problems found, those that change the answer first, each with its location and a specific fix.
2. What is established and at what scale, what conflicts, and what is unresolved.
3. What it means for the objective: supports it, weakens it, or does not bear on it.
4. The smallest useful next step within the current roadmap step and its remaining budget, if existing results cannot settle the matter. "Stop here" is a valid recommendation. Never start it yourself.

Say exactly what a check showed: the environment works, the pipeline runs, or the baseline is reproduced. A main claim also needs adequate controls and independent replication; suggest that one fresh session check it, without being told the expected answer.
