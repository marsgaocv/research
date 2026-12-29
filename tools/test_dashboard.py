"""Tests for dashboard.py: python tools/test_dashboard.py. Everything happens in a temporary project."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FIGURE = '![T](figures/%s.svg)\n- x: time\n- y: error\n- series: baseline, new\n- runs: %s\n- caption: C.\n'


def source(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()


class DashboardTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        for name in ('dashboard.py', 'dashboard.css', 'dashboard.js'):
            self.write('tools/' + name, source(name))
        self.write('README.md', '# Project\n')
        self.n = 0

    def write(self, path, text):
        path = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)

    def page(self, body, name='demo'):
        self.write('experiments/%s/README.md' % name, body)

    def run_record(self, label, status='finished', exp='demo', **more):
        self.n += 1
        rec = dict(label=label, status=status, start='2026-01-02T10:00:00Z', end='2026-01-02T12:00:00Z', duration_seconds=7200,
                   devices={'count': 2, 'type': 'A100'}, exit_code=0, commit='abcdef0123')
        rec.update(more)
        if status in ('running', 'queued'):
            rec.update(end=None, duration_seconds=None, exit_code=None)
        run_id = '%03d-%s' % (self.n, label)
        self.write('experiments/%s/runs/%s/run.json' % (exp, run_id), json.dumps(rec))
        return run_id

    def build(self, ok=True):
        p = subprocess.run([sys.executable, 'tools/dashboard.py'], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           universal_newlines=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        self.err = p.stderr
        return self.read('index') if ok else ''

    def read(self, name):
        with open(os.path.join(self.root, 'dashboard', name + '.html'), encoding='utf-8') as f:
            return f.read()

    def test_empty_template(self):
        for name in ('GOAL.md', 'METHODS.md', 'experiments/example/README.md'):
            self.write(name, source('../' + name))
        index = self.build()
        self.assertIn('No methods yet.', index)
        self.assertIn('No experiments yet.', index)
        self.assertNotIn('Method name', index)
        self.assertEqual(sorted(os.listdir(os.path.join(self.root, 'dashboard'))), ['assets', 'index.html'])

    def test_copied_example_is_planned(self):
        self.page(source('../experiments/example/README.md'))
        self.build()
        page = self.read('demo')
        self.assertEqual(page.count('class="question"'), 2)
        self.assertIn('<b>Planned</b>', page)
        self.assertNotIn('Answered', page)
        self.assertNotIn('FORMAT REFERENCE', page)

    def test_question_states(self):
        self.page('# E\n\n## Questions\n\n### A?\n\n**Answer.** Yes: it does.\n\n### B?\n\n**So far (ready for review).** Likely.\n\n'
                  '### C?\n\n**So far.** Unclear.\n\n### D?\n\n**Answer.**\n\n```\n### Not a question\n```\n')
        index = self.build()
        self.assertEqual(re.findall(r'<span class="tag[^>]*>([^<]+)', self.read('demo')), ['Answered', 'Ready for review', 'Testing', 'Testing'])
        self.assertIn('Ready for your review', index)

    def test_figure_states(self):
        cases = {'plan': ('Planned', []), 'queue': ('Queued', ['queued']), 'run': ('Running', ['running', 'finished']),
                 'ready': ('Ready to plot', ['finished']), 'fail': ('Runs did not finish', ['failed', 'interrupted'])}
        body = '# E\n\n## Questions\n\n'
        for name, (_, states) in cases.items():
            body += '### %s?\n\n%s\n' % (name, FIGURE % (name, name + '-*'))
            for i, s in enumerate(states):
                self.run_record('%s-%d' % (name, i), s)
        self.write('experiments/demo/figures/partial.svg', '<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.page(body + '### partial?\n\n' + FIGURE % ('partial', 'run-*'))
        self.build()
        page = self.read('demo')
        self.assertEqual(re.findall(r'<div class="plot"><b>([^<]+)', page), [w for w, _ in cases.values()])
        self.assertIn('Partial. 2 runs: 1 finished, 1 running', page)

    def test_retry_replaces_failure_in_state_but_stays_listed(self):
        first = self.run_record('a', 'failed')
        self.run_record('a', retry_of=first)
        self.page('# E\n\n## Questions\n\n### Q?\n\n' + FIGURE % ('a', 'a'))
        self.build()
        page = self.read('demo')
        self.assertIn('<b>Ready to plot</b><small>2 runs: 1 finished, 1 failed and retried', page)
        self.assertIn('attempt 2, a retry', page)
        self.assertIn('Failed', page)

    def test_run_counts_agree(self):
        for label, status in (('a', 'finished'), ('b', 'running'), ('c', 'queued'), ('d', 'failed')):
            self.run_record(label, status)
        self.page('# E\n\n## Questions\n\n### Q?\n\n%s\n### R?\n\n%s\n### S?\n\n%s' % (
            FIGURE % ('1', 'a, b, c, d, e'), FIGURE % ('2', 'e, f'), FIGURE % ('3', 'g-*')))
        self.build()
        page = self.read('demo')
        stand = '1 finished, 1 running, 1 queued, 1 failed; '
        self.assertIn('<b>Running</b><small>4 runs: %s1 planned run not submitted</small>' % stand, page)
        self.assertIn('<small>4 runs, 4 new: %s1 planned run not submitted</small>' % stand, page)
        self.assertIn('<small>4 runs: %s1 planned run not submitted; 8 A100-hours' % stand, page)
        self.assertIn('Behind the questions, 4 runs: %s2 planned runs not submitted; 8 A100-hours' % stand, page)
        self.assertIn('<b>Planned</b><small>2 planned runs, none submitted</small>', page)
        self.assertIn('<b>Planned</b><small>no runs yet</small>', page)
        self.assertEqual(page.count('Not submitted'), 3)          # e and f in the record, e behind the first question

    def test_reused_runs_are_counted_once(self):
        self.run_record('a')
        self.run_record('b', devices=None)
        self.page('# E\n\n## Questions\n\n### One?\n\n%s\n### Two?\n\n%s' % (FIGURE % ('1', 'a'), FIGURE % ('2', 'a, b')))
        self.page('# F\n\n## Questions\n\n### Three?\n\n' + FIGURE % ('3', 'demo:a'), 'other')
        index = self.build()
        page = self.read('demo')
        self.assertIn('Behind the questions, 2 runs, 4 A100-hours, 1 run of unknown cost', page)
        self.assertIn('2 runs, 1 new', page)
        self.assertIn('new in question 1', page)
        self.assertIn('from <a href="demo.html">', self.read('other'))
        self.assertRegex(index, r'All experiments</td><td class="n" data-l="Runs">2<.*4 A100-hours, 1 run of unknown cost')

    def test_private_details_stay_out(self):
        key = 'sk-' + 'a1' * 15
        run = self.run_record('a', command=['python', 'secret-command'], cwd='/srv/secret-cwd', note='secret-note', untracked=['secret-file'],
                              configs=[{'source': '/srv/secret-config'}], hardware={'cpu': 'secret-hardware'})
        self.write('experiments/demo/runs/%s/console.txt' % run, 'secret-log')
        self.page('# E\n\n## Setup\n\nKey %s in /home/someone/x and %s/y. ![s](figures/s.svg)\n' % (key, self.root))
        self.write('experiments/demo/figures/s.svg', '<svg xmlns="http://www.w3.org/2000/svg"><desc>/home/someone/plot.py</desc></svg>')
        self.build()
        self.assertIn('Experiment record', self.read('demo'))
        for folder, _, files in os.walk(os.path.join(self.root, 'dashboard')):
            for name in files:
                with open(os.path.join(folder, name), encoding='utf-8', errors='replace') as f:
                    text = f.read()
                for bad in ('secret-', key, '/home/someone', self.root):
                    self.assertNotIn(bad, text, name)

    def test_markup_cannot_run_or_leave_the_project(self):
        self.write('experiments/demo/notes.txt', 'x')
        self.page('# E <script>alert(1)</script>\n\n## Setup\n\n<img src=x onerror=alert(1)>\n\n[a](javascript:alert(1)) [b](notes.txt) '
                  '![c](../../../../etc/hostname.png)\n\n<details onclick="x()">\n<summary>S</summary>\n\nfold\n\n</details>\n')
        self.build()
        page = self.read('demo')
        for bad in ('<script>alert', '<img src=x', 'href="javascript', 'notes.txt', '<details onclick'):
            self.assertNotIn(bad, page)

    def test_damaged_input_warns_but_builds(self):
        self.run_record('good')
        for i, text in enumerate(('{', '[]', '{}', '{"devices": {"count": "two"}, "duration_seconds": 5, "status": "finished"}', 'null')):
            self.write('experiments/demo/runs/bad%d/run.json' % i, text)
        self.write('experiments/demo/runs/nothing/console.txt', '')
        self.page('no title\n\n## Questions\n\n### Q?\n\n<details>\nnever closed\n\n' + FIGURE % ('q', 'good, bad*'))
        index = self.build()
        self.assertIn('no readable run.json', index)
        self.assertIn('fold is not closed', index)

    def test_method_tree(self):
        self.write('METHODS.md', '# Methods\n\n## Base\n\n- Status: adopted\n- Parent: none\n\n**Idea.** B.\n\n## Child one\n\n- Status: idea\n'
                   '- Parent: [Base](#base)\n\n**Idea.** C.\n\n## Lost\n\n- Parent: [Gone](#gone)\n\n## Loop\n\n- Parent: [Loop](#loop)\n')
        index = self.build()
        self.assertRegex(index, r'(?s)id="m-base".*<ul><li><details id="m-child-one"')
        for name in ('m-lost', 'm-loop'):
            self.assertIn('id="%s"' % name, index)
        self.assertIn('names a parent that is not in the file', self.err)

    def test_formulas_everywhere(self):
        shutil.copytree(os.path.join(HERE, 'katex'), os.path.join(self.root, 'tools/katex'))
        self.write('METHODS.md', '# M\n\n## A\n\n**Idea.** Take $\\eta = 0. 5$ and go. More.\n\n$$\na_{1} < b_{2} \\\\\n*c*\n$$\n\n```math\nz_1\n```\n')
        self.page('# Rate of $x_t$\n\n## Setup\n\nCosts $5 and $6; \\$7. `$code$` Let $\\mathcal{N}(0, *s*)$.\n\n## Questions\n\n### Is $a_1$ low?\n\n'
                  '**Answer.** Yes, because the measured $k. 1 < 2$ holds: more. $$w_1$$\n\n'
                  '![Plot of $q_1$](figures/n.svg)\n- x: Step $t$\n- y: Error $e_t$\n- series: $f(a, b)$, other\n- caption: See $r_1$.\n')
        index = self.build()
        page = self.read('demo')
        tex = lambda text: re.findall(r'class="tex"[^>]*>([^<]*)<', text)
        for want in ('x_t', '\\mathcal{N}(0, *s*)', 'a_1', 'k. 1 &lt; 2', 'w_1', 'q_1', 't', 'e_t', 'f(a, b)', 'r_1'):
            self.assertIn(want, tex(page))
        self.assertIn('Costs $5 and $6; $7. <code>$code$</code>', page)
        self.assertIn('measured <span class="tex">k. 1 &lt; 2</span> holds.</span>', page)
        self.assertIn('Take <span class="tex">\\eta = 0. 5</span> and go.</span>', index)
        self.assertIn('a_{1} &lt; b_{2} \\\\\n*c*', tex(index))
        self.assertIn('z_1', tex(index))
        for name in ('katex.min.js', 'katex.min.css', 'LICENSE', 'fonts/KaTeX_Main-Regular.woff2'):
            self.assertTrue(os.path.isfile(os.path.join(self.root, 'dashboard/assets/katex', name)), name)
        self.assertIsNone(re.search(r'(?:src|href)="(?:https?:)?//', index + page))

    def test_extra_sections_are_shown(self):
        self.page('# E\n\n## Setup\n\nS.\n\n## Data *notes*\n\nKept.\n\n### Units\n\nMetres.\n')
        self.build()
        page = self.read('demo')
        self.assertIn('<h2>Data <em>notes</em></h2>', page)
        self.assertIn('Kept.', page)

    def test_pilots_are_folded_and_can_be_linked(self):
        self.run_record('p01-a')
        self.write('GOAL.md', '# G\n\n## Now\n\nResume from [P02](experiments/demo/README.md#p02--swap-the-solver).\n')
        self.page('# E\n\n## Questions\n\n### Is B faster?\n\n**So far.** See [P01](#p01--check-the-data).\n\n## Pilots\n\n'
                  '### P01 · Check the data\n\nClean. Runs: `p01-*`.\n\n### P02 · Swap the solver\n\nNo change.\n\n'
                  '### C36 · Older name\n\nKept.\n\n### C36 · Older name\n\nAgain.\n\n## Takeaways\n\nT.\n')
        index = self.build()
        page = self.read('demo')
        self.assertIn('href="demo.html#p02--swap-the-solver"', index)
        for name in ('p01--check-the-data', 'p02--swap-the-solver', 'c36--older-name', 'c36--older-name-1', 'is-b-faster'):
            self.assertEqual(page.count('id="%s"' % name), 1, name)
        self.assertRegex(page, r'<details class="record pilots"><summary>.*4 pilots.*latest: C36 · Older name')
        for name in ('p01', 'p02', 'c36'):      # short links survive a new title
            self.assertEqual(page.count('id="%s"' % name), 1, name)
        self.page('# E\n\n## Pilots\n\n### P02 · A better title\n\nX.\n\n### P03\n\nY.\n\n### Figure 1 again\n\nZ.\n', 'renamed')
        self.build()
        renamed = self.read('renamed')
        self.assertIn('<h3 id="p02--a-better-title"><span id="p02"></span>P02', renamed)
        self.assertEqual(renamed.count('id="p03"'), 1)
        self.assertNotIn('id="figure-1"', renamed)
        self.assertEqual(page.count('class="question"'), 1)
        self.assertLess(page.index('id="takeaways"'), page.index('id="pilots"'))
        self.assertLess(page.index('id="pilots"'), page.index('id="record"'))

    def test_a_question_can_name_its_runs_without_a_figure(self):
        for label in ('p05-a', 'p05-b', 'p50-a'):
            self.run_record(label)
        self.run_record('x', exp='other')
        self.page('# F\n', 'other')
        self.page('# E\n\n## Questions\n\n### Table?\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\nRuns: `p05-*`, other:x,\n`p06-a`\n\n'
                  '### Prose?\n\nRuns: planned 6, used 5.\n\n### Placeholder?\n\nRuns: [labels]\n')
        self.build()
        page = self.read('demo')
        self.assertIn('<small>3 runs, 2 new; 1 planned run not submitted</small>', page)
        self.assertIn('Runs not behind any question</span><small>1 run,', page)
        self.assertIn('Runs: planned 6, used 5.', page)
        self.assertNotIn('[labels]', page)

    def test_project_questions(self):
        self.page('# E\n\n## Questions\n\n### Is B faster?\n\n**Answer.** Yes.\n')
        self.write('GOAL.md', '# G\n\n## Questions\n\n### Does B help?\n\nSupports: [demo](experiments/demo/README.md#is-b-faster).\n')
        index = self.build()
        self.assertRegex(index, r'(?s)<section id="questions">.*<h3 id="does-b-help">.*href="demo.html#is-b-faster"')
        self.assertIn('Not on the roadmap', index)
        self.write('GOAL.md', '# G\n\n## Questions\n\n<!-- none yet -->\n')
        self.assertNotIn('id="questions"', self.build())

    def test_other_files_are_never_replaced(self):
        self.write('dashboard/index.html', 'mine')
        self.build(ok=False)
        self.assertEqual(self.read('index'), 'mine')
        self.assertEqual([n for n in os.listdir(self.root) if n.startswith('.dashboard-')], [])


if __name__ == '__main__':
    unittest.main()
