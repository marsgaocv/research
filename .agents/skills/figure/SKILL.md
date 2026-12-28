---
name: figure
description: Make and check research figures. Use when creating, changing or reviewing a plot, diagram, table or caption for an experiment page, dashboard, paper or talk. Not for throwaway exploratory plots.
license: See the notices in references/ and assets/ for adapted material (CC BY 4.0, MIT).
---

# Figure

A reader should get the main conclusion from the figure and its caption alone.

## Steps

1. **State the one message**, or the question if the result is not known. Two messages need two figures.
2. **Start from the plan.** On an experiment page, the `x`, `y`, `series`, `runs` and `caption` lines are the specification. Draw that, and report any difference.
3. **Choose the form.** See [charts.md](references/charts.md) for which chart suits which question, diagrams, tables, and examples to copy.
4. **Read values from the run files** in a script kept with the project. Never type or adjust them by hand. Plot finished analysis: do not rerun models or change statistics while plotting.
5. **Choose the style by destination.** Use one script with two outputs if both are needed.

   | Destination | Style | File |
   | --- | --- | --- |
   | Paper | `assets/paper.mplstyle` | PDF, drawn at printed size |
   | Dashboard | `paper.mplstyle`, then `assets/page.mplstyle` | SVG at the planned path |

6. **Write the caption:** what is plotted, what to notice, n and the independent unit, what the bars or bands show, and any limit that changes the reading.
7. **Look at the rendered file** at its final size. Check clipping, overlap, text size, greyscale, and at least three values against the source. Fix it and look again.

## Rules that are easy to break

**Honest**

- Show measured effects, negative results, missing values and uncertainty. Never invent, hide or silently smooth data.
- Show the independent unit and keep pairing visible. With few repeats, show every point. The caption says whether a bar is spread or uncertainty, how the interval was computed (and resampled), and any correction for multiple comparisons.
- Bars start at zero and may extend either way. Axis limits must include every point and interval. Justify a restricted axis on lines or points. A line between points is a guide unless a model was fitted; leave gaps where data are missing.
- No 3D, double axes or significance stars.

**Readable**

- Arial or Helvetica, close to the caption size. Text that is too small is the most common fault.
- Round tick values, chosen by hand. Plots are wider than tall. Faint dashed grid.
- The same method keeps its colour in every figure. Add a marker or line style, so colour is never the only cue. Avoid red with green. Panels meant to be compared share axes.
- Units on axes, and ↑ or ↓ for the better direction.
- Tables have no vertical lines. Bold only the best result in a column, and not when it cannot be told apart from the next.

For a paper figure, a layout question or anything not settled here, read the matching section of [figure-guide.md](references/figure-guide.md), the full Princeton guide. Check the venue's format. Pin plotting packages without upgrading the research environment.
