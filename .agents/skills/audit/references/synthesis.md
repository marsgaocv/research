# Combining results across experiments

1. **Set out the evidence** in one table, one row per setting: the question, effect with interval, n and unit, what differed (data, scale, noise, tuning, version), and how reliable it is. Include negative, failed and inconclusive results. Leave a cell empty rather than guess.
2. **Check that rows are comparable.** Same metric and direction? Same version of the method and baseline, or a variant selected per benchmark? Two experiments that share seeds, data or runs are not independent evidence.
3. **Compare effects, not verdicts.** "Significant here, not there" is not a conflict if the intervals agree. Look at the interval of the difference. Do not count votes, and do not average settings that differ in kind.
4. **Explain a real conflict.** List what differs between the settings, then look for a result you already have that separates the candidates: a trend along the suspected factor, per-case results, learning curves, a setting between the two. A factor found after seeing the conflict is a hypothesis, even if it fits every row.
5. **State the limits.** The range of settings covered, the nearest one where it fails, and what was never tried. "Works in 3 of 4 settings" is a description. "Works when X" is a claim, and needs a test on a setting that was not used to find X.
6. **Say what survives:** what every row supports, what only some support, and what the evidence cannot tell.

Put the result once, where the claim lives: a question under **Questions** in `GOAL.md` if it spans experiments, a method's **Evidence** in `METHODS.md`, or **Takeaways** if it concerns one experiment. Link to the questions; do not copy their numbers. A question in `GOAL.md` states what survives, what supports it, what conflicts and what is unresolved. It stays **So far** until the researcher reviews it, and is updated when a linked answer changes.

If a new run is still needed, pick the setting where the remaining explanations disagree most.
