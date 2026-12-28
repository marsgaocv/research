# Choosing and drawing a figure

`assets/charts.py` has a function for each form marked below. Copy the one you need into your script and pass it your data. `python .agents/skills/figure/assets/charts.py OUT_DIR` draws them all with synthetic data. They need matplotlib 3.6 or later and NumPy; other tools can follow the same rules.

| Question | Form | Example |
| --- | --- | --- |
| Which method is better, and does it beat a known value? | Bars from zero with every repeat, reference as a dashed line | `bars` |
| Same, but differences are small beside the values, or have either sign | Paired differences around zero | `bars` or `ablation` with `baselines=()` |
| What does each part contribute? | Horizontal bars with values, grouped by dashed separators; include the baseline at equal budget | `ablation` |
| How does a distribution move over ordered levels? | Boxes in a light-to-dark gradient of one colour, with points | `boxes` |
| How does it change with a setting? | Lines with markers and bands; log x if it spans orders of magnitude | `lines` |
| Two groups on very different ranges? | Two panels or a log axis first; a broken axis last, stated in the caption | `broken_y` |
| How does it scale, compared with a known law? | Log-log points, fitted line, dashed grey reference; dotted beyond the data | `scaling` |
| Where is the optimum at each budget? | One curve per budget in a gradient, measured points, minimum marked | adapt `lines` |
| Do two quantities agree? | Scatter with the identity line and equal axes | - |
| What varies over two settings? | Heatmap: one-colour scale, or blue-orange around a meaningful zero | - |
| What does the data or output look like? | A few real examples, with the selection rule stated | - |

**Colour.** Pair related variants as light and dark versions of one hue, and change the marker too. Grey is for baselines and references. Paper: `#1b76d2`, `#dc8969`, `#483e8c`. Dashboard: orange `#ff631f` for the main series, grey `#5f6368` for the baseline, then blue `#1a73e8`.

**Fitted lines.** State the model, the range fitted and the uncertainty of its parameters. A straight line on log axes over one decade is weak evidence for a power law.

## Diagrams

Show the core idea, not every component. Put the old and new methods side by side and colour only what changed. Text, borders and arrows are thin and black; text fills its box; no bold, capitals, shadows or grey text. Sketch three or four layouts before refining one.

Start from `assets/diagram.html`: edit the SVG, view it in a browser, and print to PDF with Chrome so that it stays vector. An experiment's setup schematic can be the same SVG.

## Tables

`assets/table.tex` has the column, spacing and rule commands. Use a table when readers need exact values, a figure when they need a pattern. Put the most important metric first, align decimals, and give the uncertainty and n.
