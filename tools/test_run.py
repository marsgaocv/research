"""Tests for run.py: python tools/test_run.py. Everything happens in a temporary project."""
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
# Stands in for Slurm: runs the --wrap script at once, or refuses.
SBATCH = '''#!%s
import os, subprocess, sys
if os.environ.get('SBATCH_FAIL'):
    sys.exit('invalid partition')
a = sys.argv[1:]
out = [x for x in a if x.startswith('--output=')][0].split('=', 1)[1]
open('sbatch-args.txt', 'w').write('\\n'.join(a))
print('4242;cluster')
sys.stdout.flush()
if not os.environ.get('SBATCH_HOLD'):
    env = dict(os.environ, SLURM_JOB_ID='4242', SLURM_JOB_NUM_NODES='1')
    subprocess.call(['sh', '-c', a[a.index('--wrap') + 1]], env=env, stdout=open(out, 'w'), stderr=subprocess.STDOUT)
''' % PY


class RunTest(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        for d in ('tools', 'experiments/demo', 'bin'):
            os.makedirs(self.path(d))
        shutil.copy(os.path.join(HERE, 'run.py'), self.path('tools'))
        self.write('experiments/demo/README.md', 'the plan\n')
        self.write('code.py', 'print(1)\n')
        self.write('.gitignore', 'sbatch-args.txt\n')
        self.write('bin/sbatch', SBATCH)
        self.write('bin/nvidia-smi', '#!/bin/sh\nprintf "0, NVIDIA A100\\n1, NVIDIA A100\\n"\n')
        for f in ('bin/sbatch', 'bin/nvidia-smi'):
            os.chmod(self.path(f), stat.S_IRWXU)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(('SLURM', 'CUDA', 'GIT_'))}
        self.env['PATH'] = self.path('bin') + os.pathsep + self.env['PATH']
        self.git('init', '-q')
        self.git('add', '.')
        self.git('commit', '-qm', 'start')

    def path(self, *parts):
        return os.path.join(self.root, *parts)

    def write(self, name, text):
        with open(self.path(name), 'w') as f:
            f.write(text)

    def read(self, *parts):
        with open(self.path(*parts)) as f:
            return f.read()

    def git(self, *a):
        subprocess.check_call(('git', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid') + a, cwd=self.root)

    def args(self, *a):
        return [PY, self.path('tools/run.py'), 'demo'] + list(a)

    def run_it(self, *a, **env):
        return subprocess.run(self.args(*a), cwd=self.root, env=dict(self.env, **env), stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, universal_newlines=True)

    def runs(self):
        base = self.path('experiments/demo/runs')
        out = []
        for d in sorted(os.listdir(base)):
            with open(os.path.join(base, d, 'run.json')) as f:
                out.append((os.path.join(base, d), json.load(f)))
        return out

    def test_success(self):
        done = self.run_it('ok', '--', PY, '-c', 'import sys; print("hi"); print("err", file=sys.stderr)')
        self.assertEqual((done.returncode, done.stdout), (0, 'hi\nerr\n'))
        (folder, r), = self.runs()
        self.assertEqual((r['status'], r['exit_code'], r['label'], r['run_id']),
                         ('finished', 0, 'ok', os.path.basename(folder)))
        self.assertEqual(self.read(folder, 'console.txt'), 'hi\nerr\n')
        self.assertEqual(self.read(folder, 'plan.md'), 'the plan\n')
        self.assertEqual((len(r['commit']), r['uncommitted'], r['untracked']), (40, False, []))
        self.assertGreaterEqual(r['duration_seconds'], 0)
        self.assertEqual(r['hardware']['gpus'], ['NVIDIA A100'] * 2)
        self.assertIsNone(r['devices'])                     # present on the machine, but not known to be used

    def test_failure_and_retry(self):
        self.assertEqual(self.run_it('bad', '--', 'sh', '-c', 'echo partial; exit 3').returncode, 3)
        first = self.runs()[0][1]
        self.assertEqual((first['status'], first['exit_code']), ('failed', 3))
        self.run_it('bad', '--retry-of', first['run_id'], '--', 'true')
        runs = self.runs()
        self.assertEqual([r['status'] for _, r in runs], ['failed', 'finished'])
        self.assertEqual(runs[1][1]['retry_of'], first['run_id'])
        self.assertEqual(self.read(runs[0][0], 'console.txt'), 'partial\n')

    def test_same_second_never_overwrites(self):
        many = [subprocess.Popen(self.args('same', '--', 'true'), cwd=self.root, env=self.env,
                                 stderr=subprocess.DEVNULL) for _ in range(8)]
        self.assertEqual([p.wait() for p in many], [0] * 8)
        self.assertEqual(len(self.runs()), 8)

    def test_missing_command_and_crash(self):
        self.assertEqual(self.run_it('gone', '--', 'no-such-program').returncode, 127)
        self.assertEqual(self.run_it('killed', '--', 'sh', '-c', 'kill -9 $$').returncode, 137)
        got = {r['label']: (r['status'], r['exit_code'], r['signal']) for _, r in self.runs()}
        self.assertEqual(got, {'gone': ('failed', 127, None), 'killed': ('failed', 137, 'SIGKILL')})

    def test_interrupt(self):
        for number, name in ((signal.SIGINT, 'SIGINT'), (signal.SIGTERM, 'SIGTERM')):
            p = subprocess.Popen(self.args(name, '--', 'sh', '-c', 'echo ready; exec sleep 60'), cwd=self.root,
                                 env=self.env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.assertEqual(p.stdout.readline(), b'ready\n')
            p.send_signal(number)
            p.communicate(timeout=20)
        for _, r in self.runs():
            self.assertEqual((r['status'], r['signal']), ('interrupted', r['label']))
            self.assertIsNotNone(r['end'])

    def test_background_process_does_not_hang(self):
        began = time.time()
        subprocess.run(self.args('bg', '--', 'sh', '-c', 'sleep 20 & echo done'), cwd=self.root, env=self.env,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.assertLess(time.time() - began, 15)
        self.assertEqual(self.runs()[0][1]['status'], 'finished')

    def test_uncommitted_changes(self):
        self.write('code.py', 'print(2)\n')
        self.write('new.py', '')
        os.makedirs(self.path('sub'))
        p = subprocess.run(self.args('dirty', '--', 'true'), cwd=self.path('sub'), env=self.env, stderr=subprocess.PIPE)
        self.assertIn(b'untracked', p.stderr)
        (folder, r), = self.runs()
        self.assertEqual((r['uncommitted'], r['untracked'], r['cwd']), (True, ['new.py'], 'sub'))
        self.git('checkout', '-q', 'code.py')
        self.git('apply', os.path.join(folder, 'changes.patch'))
        self.assertEqual(self.read('code.py'), 'print(2)\n')

    def test_configs_metrics_and_results(self):
        self.write('base.yaml', 'lr: 1\n')
        self.write('old.csv', 'old\n')
        prog = ('import os, sys, json; open("new.csv", "w").write("new"); json.dump({"acc": 1}, open("eval.json", "w"));'
                'open(os.environ["RUN_DIR"] + "/metrics.jsonl", "w").write("{}\\n");'
                'assert sys.argv[2] == os.environ["RUN_DIR"] + "/w"')
        done = self.run_it('full', '--metrics', 'eval.json', '--collect', '*.csv', '--devices', '2 x A100', '--',
                           PY, '-c', prog, '--config=base.yaml', '{run_dir}/w')
        self.assertEqual(done.returncode, 0, done.stderr)
        (folder, r), = self.runs()
        self.assertEqual(self.read(folder, r['configs'][0]['copy']), 'lr: 1\n')
        self.assertEqual(json.loads(self.read(folder, 'metrics.json')), {'acc': 1})
        self.assertEqual(self.read(folder, 'metrics.jsonl'), '{}\n')
        self.assertEqual(os.listdir(os.path.join(folder, 'results')), ['new.csv'])
        self.assertIn('unchanged', [c for c in r['collected'] if c['source'] == 'old.csv'][0]['note'])
        self.assertEqual(r['devices'], {'count': 2, 'type': 'A100'})

    def test_gpus_from_restriction(self):
        self.run_it('one', '--', 'true', CUDA_VISIBLE_DEVICES='1')
        self.run_it('none', '--', 'true', CUDA_VISIBLE_DEVICES='')
        got = {r['label']: r['devices'] for _, r in self.runs()}
        self.assertEqual(got, {'one': {'count': 1, 'type': 'NVIDIA A100'}, 'none': None})

    def test_without_git(self):
        shutil.rmtree(self.path('.git'))
        self.assertEqual(self.run_it('nogit', '--', 'true').returncode, 0)
        self.assertEqual((self.runs()[0][1]['commit'], self.runs()[0][1]['uncommitted']), (None, None))

    def test_slurm(self):
        done = self.run_it('job', '--slurm', '--gres=gpu:1 --time=1:00', '--', 'sh', '-c', 'echo "a  b"; exit 2')
        self.assertEqual(done.returncode, 0, done.stderr)
        (folder, r), = self.runs()
        self.assertEqual((r['status'], r['exit_code'], r['slurm']['job_id']), ('failed', 2, '4242'))
        self.assertEqual(self.read(folder, 'console.txt'), 'a  b\n')
        self.assertEqual(self.read(folder, 'slurm-job-id.txt'), '4242\n')
        self.assertIn('--gres=gpu:1\n--time=1:00', self.read('sbatch-args.txt'))

    def test_slurm_queued_refused_and_restarted(self):
        self.run_it('held', '--slurm', '', '--', 'true', SBATCH_HOLD='1')
        folder, r = self.runs()[0]
        self.assertEqual((r['status'], r['start'], r['plan']), ('queued', None, 'plan.md'))
        r['status'] = 'running'                             # as if the node died during the first attempt
        with open(os.path.join(folder, 'run.json'), 'w') as f:
            json.dump(r, f)
        self.run_it('held', '--queued-run', r['run_id'], '--', 'true', SLURM_JOB_ID='4242', SLURM_RESTART_COUNT='1')
        (_, a), (_, b) = self.runs()
        self.assertEqual((a['status'], a['end'], b['status'], b['retry_of']),
                         ('interrupted', None, 'finished', a['run_id']))
        self.assertEqual(self.run_it('refused', '--slurm', '', '--', 'true', SBATCH_FAIL='1').returncode, 1)
        last = [r for _, r in self.runs() if r['label'] == 'refused'][0]
        self.assertEqual(last['status'], 'failed')
        self.assertIn('invalid partition', last['note'])

    def test_bad_usage_leaves_nothing(self):
        for a in (['x'], ['a/b', '--', 'true'], ['x', '--devices', 'many', '--', 'true'],
                  ['x', '--slurm', '--array=1-3', '--', 'true'], ['x', '--retry-of', 'no', '--', 'true']):
            self.assertEqual(self.run_it(*a).returncode, 2, a)
        self.assertEqual(self.run_it('x', '--', 'true', SLURM_STEP_NUM_TASKS='4').returncode, 2)
        self.assertFalse(os.path.exists(self.path('experiments/demo/runs')))


if __name__ == '__main__':
    unittest.main()
