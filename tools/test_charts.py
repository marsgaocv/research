"""Checks that the example charts never hide data: python tools/test_charts.py. Skipped without matplotlib."""
import os
import sys
import unittest

import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', '.agents', 'skills', 'figure', 'assets')
READY = all(importlib.util.find_spec(name) for name in ('matplotlib', 'numpy'))
if READY:
    sys.path.insert(0, ASSETS)
    sys.dont_write_bytecode = True
    import charts
    import matplotlib.pyplot as plt
    import numpy as np

CASES = {
    'positive': [[8.0, 8.4, 7.9], [6.1, 6.9, 6.4]],
    'negative': [[-3.0, -3.3, -2.8], [-1.0, -1.4, -0.9]],
    'mixed': [[2.0, 2.2, 1.9], [-1.5, -1.2, -1.9]],
    'positive mean, interval below zero': [[0.1, 2.0, 0.2], [3.0, 3.1, 3.2]],
    'negative mean, points above zero': [[-2.0, 0.4, -0.3], [-3.0, -3.1, -3.2]],
    'one repeat': [[-2.0], [1.0]],
    'all zero': [[0.0, 0.0], [0.0, 0.0]],
}


@unittest.skipUnless(READY, 'needs matplotlib and numpy')
class ChartTest(unittest.TestCase):
    def setUp(self):
        plt.style.use(os.path.join(ASSETS, 'paper.mplstyle'))
        self.addCleanup(plt.close, 'all')

    def check(self, axis_limits, repeats):
        lo, hi = axis_limits
        self.assertLess(lo, hi)
        self.assertTrue(lo <= 0 <= hi, 'zero is missing')
        for r in repeats:
            ends = list(r)
            if len(r) > 1:
                half = charts.interval(r)
                ends += [np.mean(r) - half, np.mean(r) + half]
            self.assertTrue(lo <= min(ends) and max(ends) <= hi, '%s outside %s' % (ends, (lo, hi)))

    def test_bars_show_every_point_and_interval(self):
        for name, repeats in CASES.items():
            with self.subTest(name):
                fig, ax = plt.subplots()
                charts.bars(ax, ['a', 'b'], repeats)
                self.check(ax.get_ylim(), repeats)
                self.assertTrue(all(p.get_y() == 0 for p in ax.patches), 'a bar does not start at zero')

    def test_bars_show_the_reference(self):
        for value in (-9.0, 20.0):
            fig, ax = plt.subplots()
            charts.bars(ax, ['a', 'b'], CASES['mixed'], (value, 'known'))
            self.assertTrue(ax.get_ylim()[0] <= value <= ax.get_ylim()[1])

    def test_ablation_shows_every_point_interval_and_number(self):
        for name, repeats in CASES.items():
            with self.subTest(name):
                fig, ax = plt.subplots()
                charts.ablation(ax, ['a', 'b'], repeats, fmt='{:+.2f}')
                self.check(ax.get_xlim(), repeats)
                self.assertTrue(all(p.get_x() == 0 for p in ax.patches), 'a bar does not start at zero')
                fig.canvas.draw()
                frame = ax.get_window_extent()
                for text in ax.texts:
                    box = text.get_window_extent()
                    self.assertTrue(frame.x0 <= box.x0 and box.x1 <= frame.x1, 'number outside the axes: ' + text.get_text())

    def test_interval(self):
        self.assertAlmostEqual(charts.interval([1, 2, 3]), 4.30 / np.sqrt(3), places=2)
        self.assertTrue(np.isnan(charts.interval([1])))


if __name__ == '__main__':
    unittest.main()
