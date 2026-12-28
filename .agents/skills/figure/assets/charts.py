"""Matplotlib examples to copy from, not a library. See ../references/charts.md for which to use.

Copy the function you need into your own script and read its data from the run files.
Preview all of them, with synthetic data:  python charts.py OUT_DIR

Adapted from the plot templates by Wenhao Chai, github.com/wenhaochai/codex-plugins, commit 9d5a4eb,
MIT according to its README. Changes: restyled after the Princeton Figure & Table Guide, bars start at zero,
independent repeats and intervals shown, data passed in as arguments.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mc
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, SALMON, PURPLE, GREY = "#1b76d2", "#dc8969", "#483e8c", "#777777"
MARKERS = ["o", "s", "^", "D", "v"]
T95 = [0, 12.71, 4.30, 3.18, 2.78, 2.57, 2.45, 2.36, 2.31, 2.26]  # two-sided 95% t, by degrees of freedom


def mix(color, target, amount):
    """Blend a colour toward another; use it for lighter or darker versions of one hue."""
    a, b = np.array(mc.to_rgb(color)), np.array(mc.to_rgb(target))
    return mc.to_hex(a * (1 - amount) + b * amount)


def gradient(color, n):
    """n steps from light to dark, for ordered levels."""
    steps = [mix(color, "white", w) for w in np.linspace(0.65, 0, max(n - 1, 1))]
    return (steps + [mix(color, "black", 0.25)])[:n]


def interval(values):
    """Half-width of the 95% t interval of the mean over independent repeats."""
    n = len(values)
    if n < 2:
        return np.nan
    t = T95[n - 1] if n <= len(T95) else 1.96 + 2.5 / (n - 1)
    return t * np.std(values, ddof=1) / np.sqrt(n)


def span(repeats, *extra):
    """Axis limits that keep zero and still hold every point, interval and extra value."""
    ends = [0.0] + [v for v in extra if v is not None]
    for r in repeats:
        ends += [np.min(r), np.max(r)]
        if len(r) > 1:
            ends += [np.mean(r) - interval(r), np.mean(r) + interval(r)]
    lo, hi = min(ends), max(ends)
    if lo == hi:                                 # everything is zero
        return -1.0, 1.0
    pad = 0.06 * (hi - lo)
    return (lo - pad if lo < 0 else 0), (hi + pad if hi > 0 else 0)


def bars(ax, names, repeats, reference=None, ylabel="", baselines=(0,)):
    """Methods with every repeat shown; `reference` is (value, label). Works for signed effects: pass baselines=()."""
    x = np.arange(len(names))
    colors = [GREY if i in baselines else BLUE for i in x]
    ax.bar(x, [np.mean(r) for r in repeats], width=0.62, color=[mix(c, "white", 0.35) for c in colors],
           edgecolor="black", yerr=np.nan_to_num([interval(r) for r in repeats]), capsize=3, error_kw=dict(lw=0.9))
    for i, r in enumerate(repeats):
        ax.scatter(i + np.linspace(-0.14, 0.14, len(r)), r, s=9, color="black", zorder=3, linewidths=0)
    if reference is not None:
        ax.axhline(reference[0], ls="--", lw=1, color="black", zorder=2)
        ax.annotate(reference[1], (1, reference[0]), xycoords=("axes fraction", "data"),
                    xytext=(-2, 2), textcoords="offset points", ha="right", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(span(repeats, reference and reference[0]))
    ax.axhline(0, lw=0.8, color="black")
    ax.set_ylabel(ylabel)
    ax.grid(axis="x", visible=False)


def ablation(ax, rows, repeats, groups=(), baselines=(0,), xlabel="", fmt="{:.2f}"):
    """One row per component, with every repeat and the mean as a number. Works for signed effects.

    `groups` are row numbers with a separator after them. Rows in `baselines` are grey.
    """
    y = -np.arange(len(rows))
    mean, half = [np.mean(r) for r in repeats], np.nan_to_num([interval(r) for r in repeats])
    colors = [GREY if i in baselines else BLUE for i in range(len(rows))]
    ax.barh(y, mean, xerr=half, height=0.62, color=[mix(c, "white", 0.35) for c in colors],
            edgecolor="black", capsize=2.5, error_kw=dict(lw=0.9))
    lo, hi = span(repeats)
    room = 0.2 * (hi - lo)                       # for the numbers, beyond the last point or interval
    for yi, m, h, r in zip(y, mean, half, repeats):
        ax.scatter(r, yi + np.linspace(-0.14, 0.14, len(r)), s=7, color="black", zorder=3, linewidths=0)
        ends = list(r) + ([m - h, m + h] if len(r) > 1 else [])
        side = 1 if m >= 0 else -1
        ax.annotate(fmt.format(m), (max(ends) if side > 0 else min(ends), yi), xytext=(4 * side, 0),
                    textcoords="offset points", va="center", ha="left" if side > 0 else "right", fontsize=8.5)
    for g in groups:
        ax.axhline(-g - 0.5, ls="--", lw=0.8, color=GREY)
    ax.set_yticks(y)
    ax.set_yticklabels(rows)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(lo - room if min(mean) < 0 else lo, hi + room if max(mean) >= 0 else hi)
    ax.axvline(0, lw=0.8, color="black")
    ax.set_xlabel(xlabel)
    ax.grid(axis="y", visible=False)


def boxes(ax, levels, repeats, xlabel=""):
    """Distributions over ordered levels, light to dark. Needs about ten or more units per level."""
    pos = -np.arange(len(levels))
    bp = ax.boxplot(repeats, vert=False, positions=pos, widths=0.55, patch_artist=True, showfliers=False,
                    medianprops=dict(color="black", lw=1.2))
    for patch, color in zip(bp["boxes"], gradient(BLUE, len(levels))):
        patch.set_facecolor(mix(color, "white", 0.2))
    jitter = np.random.default_rng(0)
    for p, r in zip(pos, repeats):
        ax.scatter(r, p + jitter.uniform(-0.14, 0.14, len(r)), s=6, color="black", linewidths=0, zorder=3)
    ax.set_yticks(pos)
    ax.set_yticklabels(levels)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(pos[-1] - 0.6, 0.6)
    ax.set_xlabel(xlabel)
    ax.grid(axis="y", visible=False)


def lines(ax, x, series, xlabel="", ylabel="", legend=True):
    """`series` maps a name to (repeats by x array, colour). Use light and dark of one hue for related variants."""
    for i, (name, (y, color)) in enumerate(series.items()):
        y = np.asarray(y)
        half = [interval(y[:, j]) for j in range(y.shape[1])]
        mean = y.mean(axis=0)
        ax.fill_between(x, mean - half, mean + half, color=color, alpha=0.16, lw=0)
        ax.plot(x, mean, color=color, marker=MARKERS[i % 5], mec="white", mew=0.6, label=name)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if legend:
        ax.legend()


def broken_y(fig, x, top, bottom, xlabel="", ylabel=""):
    """Two groups on separate ranges. Say in the caption that the axis is broken. Prefer two panels or a log axis."""
    hi, lo = fig.subplots(2, 1, sharex=True)
    lines(hi, x, top)
    lines(lo, x, bottom, xlabel=xlabel)
    hi.spines["bottom"].set_visible(False)
    lo.spines["top"].set_visible(False)
    hi.tick_params(bottom=False)
    slash = dict(marker=[(-1, -0.6), (1, 0.6)], markersize=8, ls="none", color="black", mew=0.8, clip_on=False)
    hi.plot([0, 1], [0, 0], transform=hi.transAxes, **slash)
    lo.plot([0, 1], [1, 1], transform=lo.transAxes, **slash)
    fig.supylabel(ylabel, fontsize=9)
    return hi, lo


def scaling(ax, x, series, reference=None, xlabel="", ylabel=""):
    """Log-log points with fitted power laws. `reference` is (exponent, label), drawn dashed for its slope only.

    The fit is dotted outside the measured range. The exponent's uncertainty belongs in the caption.
    """
    x = np.asarray(x, float)
    wide = np.array([x[0] / 1.6, x[-1] * 1.6])
    for i, (name, (y, color)) in enumerate(series.items()):
        slope, offset = np.polyfit(np.log10(x), np.log10(y), 1)
        law = lambda q: 10 ** (offset + slope * np.log10(q))
        ax.plot(wide, law(wide), color=color, ls=":", lw=1.2)
        ax.plot(x[[0, -1]], law(x[[0, -1]]), color=color)
        ax.plot(x, y, ls="none", marker=MARKERS[i % 5], color=color, mec="white", mew=0.6,
                label="%s: exponent %.2f" % (name, slope))
    if reference:
        exponent, label = reference
        start = min(min(y) for y, _ in series.values()) * 0.45
        ax.plot(x[[0, -1]], start * (x[[0, -1]] / x[0]) ** exponent, color=GREY, ls="--", label=label)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend()


def preview(out):
    """Synthetic data only."""
    rng = np.random.default_rng(0)
    plt.style.use(os.path.join(HERE, "paper.mplstyle"))
    os.makedirs(out, exist_ok=True)

    def save(fig, name):
        for ext in ("pdf", "png"):
            fig.savefig(os.path.join(out, "%s.%s" % (name, ext)))
        plt.close(fig)

    fig, ax = plt.subplots()
    bars(ax, ["baseline", "method A", "method B"], [rng.normal(m, 0.5, 5) for m in (8.1, 6.4, 6.9)],
         (7.8, "published baseline"), "error (%) ↓")
    save(fig, "bars")

    fig, ax = plt.subplots()
    bars(ax, ["clean", "mild noise", "strong noise"], [rng.normal(m, 0.5, 5) for m in (-1.6, -0.2, 0.9)],
         ylabel="change in error (%) ↓", baselines=())
    save(fig, "bars_signed")

    fig, ax = plt.subplots(figsize=(3.4, 2.2))
    ablation(ax, ["baseline", "+ part 1", "+ part 2", "+ part 3", "baseline, 2× budget"],
             [rng.normal(m, 0.05, 4) for m in (1.97, 1.80, 1.66, 1.45, 1.67)], groups=(0, 3), baselines=(0, 4),
             xlabel="error ↓")
    save(fig, "ablation")

    fig, ax = plt.subplots(figsize=(3.4, 1.7))
    ablation(ax, ["remove part 1", "remove part 2", "remove part 3"], [rng.normal(m, 0.1, 4) for m in (0.31, 0.03, -0.16)],
             baselines=(), xlabel="change in error ↓", fmt="{:+.2f}")
    save(fig, "ablation_signed")

    fig, ax = plt.subplots(figsize=(3.4, 2.0))
    boxes(ax, ["0×", "0.5×", "1×", "2×"], [rng.normal(m, 2, 14) for m in (57, 62, 66, 67)], "score ↑")
    ax.set_xticks([55, 60, 65, 70])  # round ticks, chosen by hand
    save(fig, "boxes")

    x = np.array([1, 2, 4, 8, 16])
    noisy = lambda m: np.array(m) + rng.normal(0, 0.006, (4, 5))
    a = {"A, small": (noisy([.58, .54, .51, .50, .50]), mix(BLUE, "white", 0.45)),
         "A, large": (noisy([.55, .50, .47, .46, .455]), BLUE)}
    b = {"B, small": (noisy([.24, .22, .21, .205, .20]), mix(SALMON, "white", 0.35)),
         "B, large": (noisy([.21, .19, .18, .178, .175]), SALMON)}
    fig, ax = plt.subplots()
    lines(ax, x, a, "size", "error ↓")
    ax.set_xscale("log", base=2)
    ax.set_xticks(x)
    ax.set_xticklabels(x)
    ax.set_yticks([0.45, 0.50, 0.55, 0.60])
    save(fig, "lines")

    fig = plt.figure(figsize=(3.4, 2.7))
    hi, lo = broken_y(fig, x, a, b, "size", "error ↓")
    lo.set_xticks([1, 4, 8, 16])
    lo.set_yticks([0.15, 0.20, 0.25])
    save(fig, "broken_y")

    n = np.array([1e3, 3e3, 1e4, 3e4, 1e5])
    law = lambda c, p: c * n ** p * np.exp(rng.normal(0, 0.05, 5))
    fig, ax = plt.subplots()
    scaling(ax, n, {"dense": (law(2e-6, 1.52), SALMON), "sparse": (law(3e-5, 1.04), BLUE)},
            (1.0, "linear, for reference"), "problem size", "time (s) ↓")
    save(fig, "scaling")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    preview(sys.argv[1])
