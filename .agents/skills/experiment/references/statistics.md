# Statistics for small experiments

Use the field's standard method when there is one. This page covers mistakes that are common everywhere.

## Independent unit

Ask what you would have to repeat to be surprised by a different answer: a training run, a subject, a problem instance, a simulated system. That is the unit, and n is how many you have.

- Test examples scored by one trained model, time steps of one simulation, or cells from one animal are not independent repeats of the method. They measure precision for that one run.
- A retry or resume of the same repeat adds nothing to n. Nor does rerunning the same seed and data.
- Repeat the source of variation that the claim covers. Seeds alone say nothing about new datasets.
- Average within each unit first, then compare across units, or use a model with both levels.

## Pairing and blocking

Give each method the same seeds, splits or instances where possible, then analyse the differences. This removes shared variation, often most of it. Randomize or interleave the order when machines or conditions drift. Keep the pairing in the analysis and in the figure.

## How many repeats

Let s be the standard deviation between units and d the smallest effect that matters. For about 80% power at the 5% level (two-sided):

- two separate groups: about 16 (s/d)² per group
- paired: about 8 (s/d)² pairs, with s now the standard deviation of the differences

These are approximate and optimistic when the result is below about ten. Get s from pilot or past runs, not from the held-out comparison. If the number is unaffordable, reduce noise, pair, pick a more sensitive metric, or ask a question about a larger effect.

## Reporting

- Give the effect in its natural unit with an interval, n, the unit and the method. A p-value alone is not a result.
- With few repeats, show every point. A 95% t interval for a mean is ± 2.5 s for n = 3, ± 1.2 s for n = 5 and ± 0.7 s for n = 10. Bootstrap intervals are too narrow at such sizes.
- Say whether bars show standard deviation (spread) or a confidence interval (uncertainty of the mean). Overlapping intervals do not settle a comparison; look at the interval of the difference.
- Compare the effect with the smallest one that matters. An effect can be clear and useless, or large and uncertain.
- Report proportions with their counts. For ratios and speedups, work on the log scale or give the geometric mean.

## Many comparisons

Count everything that was tried: variants, metrics, subsets, checkpoints. Name one primary comparison in advance. Correct the rest (Holm for a few, false discovery rate for many) or label them exploratory. The best of many configurations looks better than it is, so confirm it on data or repeats that did not choose it.

## No difference

"Not significant" may only mean too few repeats. To claim equivalence, set a margin in advance and show that the interval of the difference lies inside it.

## Stopping

Fix n or a stopping rule first. Adding repeats until a result appears inflates false positives. If repeats were added after looking, say so.

## One expensive run

Report it as one run with no between-run uncertainty. Estimate the variation from cheaper runs and say that this is an assumption. Claim only effects much larger than it, or word the result as a demonstration.
