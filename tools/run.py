#!/usr/bin/env python3
"""Run a command and record it under experiments/<experiment>/runs/<run_id>/.

  python tools/run.py <experiment> <label> [options] -- <command>

Local:
  python tools/run.py sparse size-1e6 -- ./solve --n 1000000
  python tools/run.py lm base --devices 2xA100 --collect 'out/*.json' -- python train.py -c base.yaml

Slurm, submitted by this script (the options go to sbatch unchanged):
  python tools/run.py lm base --slurm "--gres=gpu:1 --time=2:00:00" -- python train.py

Slurm, inside your own job script (put this script outside srun):
  python tools/run.py lm base -- srun python train.py

The program needs no changes. If useful, it can write metrics.json or metrics.jsonl to the folder in $RUN_DIR,
or take that folder as an argument: write {run_dir} in the command.
Environment variables are not recorded, since they may hold secrets.
"""
import argparse
import datetime
import glob
import json
import os
import platform
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_TYPES = ('.yaml', '.yml', '.json', '.toml', '.ini', '.cfg')
MAX_CONFIG, MAX_COLLECT = 1 << 20, 10 << 20      # larger files stay where they are
NOT_RUNS = [':/', ':(top,exclude,glob)experiments/*/runs/**']


def warn(text):
    print('run.py: ' + text, file=sys.stderr)


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def output(*cmd):
    """The command's output, or None if it is missing or fails."""
    try:
        done = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60)
        return done.stdout if done.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def save(folder, rec):
    """Replace run.json in one step, so a reader never sees half a file."""
    path = os.path.join(folder, 'run.json')
    with open(path + '.tmp', 'w') as f:
        json.dump(rec, f, indent=2)
        f.write('\n')
    os.replace(path + '.tmp', path)


def load(folder):
    with open(os.path.join(folder, 'run.json')) as f:
        return json.load(f)


def new_folder(exp_dir, label):
    base = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d-%H%M%S-') + label
    for n in range(1, 1000):
        run_id = base if n == 1 else '%s-%d' % (base, n)
        try:
            os.makedirs(os.path.join(exp_dir, 'runs', run_id))
            return run_id
        except FileExistsError:
            pass
    sys.exit('run.py: could not create a run folder')


def git_state(folder):
    """The commit, whether anything differed from it, and the tracked changes themselves."""
    git = ('git', '--no-optional-locks')
    commit = output(*git, 'rev-parse', '--verify', 'HEAD')
    if commit is None:
        return {'commit': None, 'uncommitted': None, 'untracked': None}
    patch = output(*git, 'diff', '--binary', 'HEAD', '--', *NOT_RUNS)
    extra = output(*git, 'ls-files', '--others', '--exclude-standard', '--full-name', '-z', '--', *NOT_RUNS)
    if patch:
        with open(os.path.join(folder, 'changes.patch'), 'wb') as f:
            f.write(patch)
    names = None if extra is None else [n for n in os.fsdecode(extra).split('\0') if n]
    if names:
        warn('%d untracked file(s) are listed in run.json, but only those given with --config are saved' % len(names))
    known = patch is not None and names is not None
    return {'commit': commit.decode().strip(), 'uncommitted': bool(patch or names) if known else None,
            'untracked': names}


def hardware():
    """One look at launch; nothing is monitored. The host name is left out on purpose."""
    cpu = None
    try:
        with open('/proc/cpuinfo') as f:
            cpu = next((line.split(':', 1)[1].strip() for line in f if line.startswith('model name')), None)
    except OSError:
        pass
    listed = output('nvidia-smi', '--query-gpu=index,name', '--format=csv,noheader')
    gpus = None if listed is None else dict(
        [s.strip() for s in line.split(',', 1)] for line in listed.decode().splitlines() if ',' in line)
    visible = os.environ.get('CUDA_VISIBLE_DEVICES')
    if gpus is not None and visible is not None:
        ids = [v.strip() for v in visible.split(',') if v.strip() not in ('', '-1')]
        gpus = {i: gpus[i] for i in ids} if all(i in gpus for i in ids) else None
    return {'system': platform.system(), 'machine': platform.machine(), 'cpu': cpu or platform.processor() or None,
            'cpus': len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else os.cpu_count(),
            'gpus': None if gpus is None else list(gpus.values())}


def devices(text, gpus):
    """What the run is charged for: as declared, else the GPUs it was restricted to, else unknown."""
    if text == 'cpu':
        return {'count': 0, 'type': 'CPU'}
    if text:
        count, kind = re.match(r'(\d+)\s*x\s*(.+)$', text).groups()
        return {'count': int(count), 'type': kind}
    restricted = any(os.environ.get(k) for k in ('CUDA_VISIBLE_DEVICES', 'SLURM_JOB_GPUS'))
    if restricted and gpus and len(set(gpus)) == 1:
        return {'count': len(gpus), 'type': gpus[0]}
    return None


def slurm_info():
    env = os.environ
    if not env.get('SLURM_JOB_ID'):
        return None
    return {'job_id': env['SLURM_JOB_ID'], 'array_job_id': env.get('SLURM_ARRAY_JOB_ID'),
            'array_task_id': env.get('SLURM_ARRAY_TASK_ID'), 'nodes': env.get('SLURM_JOB_NUM_NODES'),
            'restarts': int(env.get('SLURM_RESTART_COUNT') or 0)}


def copy_in(source, folder, sub):
    """Copy a file into the run folder without overwriting another; return the path inside the folder."""
    os.makedirs(os.path.join(folder, sub), exist_ok=True)
    name, n = os.path.basename(source), 1
    while os.path.exists(os.path.join(folder, sub, name)):
        n += 1
        name = '%d-%s' % (n, os.path.basename(source))
    shutil.copyfile(source, os.path.join(folder, sub, name))
    return sub + '/' + name


def save_configs(folder, named, command):
    found = list(named)
    for arg in command[1:]:
        path = arg.split('=', 1)[1] if arg.startswith('-') and '=' in arg else arg
        if path.lower().endswith(CONFIG_TYPES) and os.path.isfile(path) and os.path.getsize(path) <= MAX_CONFIG:
            found.append(path)
    return [{'source': p, 'copy': copy_in(p, folder, 'configs')} for p in dict.fromkeys(found)]


def matches(patterns):
    """Files matching the patterns, with enough detail to tell whether a run changed them."""
    found = {}
    for pattern in patterns:
        for path in glob.glob(pattern, recursive=True):
            if os.path.isfile(path):
                stat = os.stat(path)
                found[path] = (stat.st_mtime_ns, stat.st_size, stat.st_ino)
    return found


def collect(folder, args, before):
    """Copy result files this run wrote. Files left over from earlier runs are never taken."""
    out, patterns = [], args.collect + args.metrics
    after = matches(patterns)
    for pattern in patterns:
        if not matches([pattern]):
            warn('nothing matches ' + pattern)
    metrics = matches(args.metrics)
    for path, stat in after.items():
        item = {'source': path, 'bytes': stat[1], 'copy': None}
        if before.get(path) == stat:
            item['note'] = 'not collected: unchanged by this run'
        elif stat[1] > MAX_COLLECT:
            item['note'] = 'not copied: larger than 10 MB'
        elif path in metrics:
            name = 'metrics.jsonl' if path.endswith('.jsonl') else 'metrics.json'
            if os.path.exists(os.path.join(folder, name)):
                item['note'] = 'not copied: the run already has ' + name
            else:
                shutil.copyfile(path, os.path.join(folder, name))
                item['copy'] = name
        else:
            item['copy'] = copy_in(path, folder, 'results')
        if 'note' in item:
            warn('%s: %s' % (path, item['note']))
        out.append(item)
    return out


def execute(command, folder, echo):
    """Run the command, copying its output to console.txt. Return its exit code and any signal we received."""
    got = []
    env = dict(os.environ, RUN_DIR=folder)
    env.setdefault('PYTHONUNBUFFERED', '1')      # otherwise Python programs hold back piped output
    with open(os.path.join(folder, 'console.txt'), 'wb', buffering=0) as log:
        old, child = {}, None

        def forward(number, frame):
            got.append(number)
            if child is not None and child.poll() is None:
                try:
                    os.killpg(child.pid, number)
                except ProcessLookupError:
                    pass

        for name in ('SIGINT', 'SIGTERM', 'SIGHUP'):
            number = getattr(signal, name)
            if signal.getsignal(number) != signal.SIG_IGN:       # leave nohup alone
                old[number] = signal.signal(number, forward)
        try:
            try:
                child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
                                         start_new_session=True)
            except OSError as e:
                message = 'run.py: cannot start the command: %s' % e
                log.write((message + '\n').encode())
                print(message, file=sys.stderr)
                return (127 if isinstance(e, FileNotFoundError) else 126), None
            if got:                              # a signal arrived while the program was starting
                os.killpg(child.pid, got[-1])

            def tee():
                screen = echo
                while True:
                    data = os.read(child.stdout.fileno(), 65536)
                    if not data:
                        return
                    log.write(data)
                    if screen:
                        try:
                            sys.stdout.buffer.write(data)
                            sys.stdout.buffer.flush()
                        except (OSError, ValueError):            # the terminal went away; keep logging
                            screen = False

            reader = threading.Thread(target=tee, daemon=True)
            reader.start()
            code = child.wait()
            reader.join(5)                       # do not wait for ever on processes it left behind
            return code, (got[0] if got else None)
        finally:
            for number, handler in old.items():
                signal.signal(number, handler)


def submit(args, folder, rec, own):
    """Queue the same command. The job starts this script again, which then fills in the record."""
    log = os.path.join(folder, 'slurm.txt')
    again = [sys.executable, os.path.abspath(__file__)] + own + ['--queued-run', rec['run_id'], '--'] + args.command
    sent = subprocess.run(
        ['sbatch', '--parsable', '--job-name=' + args.label, '--chdir=' + os.getcwd(), '--output=' + log]
        + shlex.split(args.slurm) + ['--wrap', 'exec ' + ' '.join(map(shlex.quote, again))],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if sent.returncode:
        raise RuntimeError('sbatch failed: ' + sent.stderr.decode(errors='replace').strip())
    # A separate file: the job may already have started and be writing run.json.
    job = sent.stdout.decode().strip().split(';')[0]
    with open(os.path.join(folder, 'slurm-job-id.txt'), 'w') as f:
        f.write(job + '\n')
    print('submitted job %s: %s' % (job, os.path.relpath(folder)))


def parse(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                usage='run.py <experiment> <label> [options] -- <command>', allow_abbrev=False)
    p.add_argument('experiment', help='a folder in experiments/')
    p.add_argument('label', help='what was run; figures refer to it. Repeats and retries may share a label')
    p.add_argument('--devices', metavar='2xA100', help='what to charge the run for, or "cpu"')
    p.add_argument('--config', action='append', default=[], metavar='FILE',
                   help='also save this file; config files named in the command are saved already')
    p.add_argument('--metrics', action='append', default=[], metavar='FILE',
                   help='save this as metrics.json, or metrics.jsonl if it ends in .jsonl')
    p.add_argument('--collect', action='append', default=[], metavar='PATTERN', help='copy matching results afterwards')
    p.add_argument('--retry-of', metavar='RUN_ID', help='the earlier run this one repeats')
    p.add_argument('--slurm', metavar='OPTIONS', help='submit with sbatch, using these options')
    p.add_argument('--queued-run', help=argparse.SUPPRESS)
    own = argv[:argv.index('--')] if '--' in argv else argv
    args = p.parse_args(own)
    args.command = argv[len(own) + 1:]
    if not args.command:
        p.error('put the command after --')
    if not re.match(r'[A-Za-z0-9][A-Za-z0-9._-]*$', args.label):
        p.error('a label may use letters, digits, dot, dash and underscore')
    if args.devices and args.devices != 'cpu' and not re.match(r'\d+\s*x\s*.+$', args.devices):
        p.error('write devices as COUNTxTYPE, such as 2xA100, or cpu')
    args.exp_dir = os.path.join(ROOT, 'experiments', args.experiment)
    if os.path.basename(args.experiment) != args.experiment or not os.path.isdir(args.exp_dir):
        p.error('no folder experiments/%s; copy experiments/example first' % args.experiment)
    for path in args.config:
        if not os.path.isfile(path):
            p.error('no such config file: ' + path)
    if args.retry_of and not os.path.isfile(os.path.join(args.exp_dir, 'runs', args.retry_of, 'run.json')):
        p.error('no such run: ' + args.retry_of)
    if args.slurm is not None and re.search(r'(^|\s)(--array|-a)', args.slurm):
        p.error('for a job array, call run.py inside your own job script')
    if int(os.environ.get('SLURM_STEP_NUM_TASKS') or 1) > 1:
        p.error('run.py was started once per task; use: run.py ... -- srun <command>')
    return args, own


def main(argv):
    args, own = parse(argv)
    queued, retry_of, job = args.queued_run, args.retry_of, slurm_info()
    if queued:
        folder = os.path.join(args.exp_dir, 'runs', queued)
        rec = load(folder)
        if rec['status'] != 'queued':            # Slurm restarted the job: keep the old attempt, start another
            if rec['status'] == 'running':
                rec.update(status='interrupted', note='Slurm restarted the job; the end time was not recorded')
                save(folder, rec)
            retry_of, queued = queued, None
    if not queued:
        run_id = new_folder(args.exp_dir, args.label)
        folder = os.path.join(args.exp_dir, 'runs', run_id)
        rec = {'run_id': run_id, 'experiment': args.experiment, 'label': args.label, 'status': 'queued',
               'command': args.command, 'cwd': os.path.relpath(os.getcwd(), ROOT), 'submitted': now(), 'start': None,
               'end': None, 'duration_seconds': None, 'exit_code': None, 'signal': None, 'devices': None,
               'commit': None, 'uncommitted': None, 'untracked': None, 'plan': None, 'configs': [], 'collected': [],
               'hardware': None, 'slurm': None, 'retry_of': retry_of, 'note': None}
        save(folder, rec)
    try:
        plan = os.path.join(args.exp_dir, 'README.md')
        if not queued and os.path.isfile(plan):
            shutil.copyfile(plan, os.path.join(folder, 'plan.md'))
            rec['plan'] = 'plan.md'
            save(folder, rec)
        if args.slurm is not None and not args.queued_run:
            submit(args, folder, rec, own)
            return 0
        rec.update(git_state(folder), hardware=hardware(), slurm=job, configs=save_configs(folder, args.config, args.command))
        rec['devices'] = devices(args.devices, rec['hardware']['gpus'])
        before = matches(args.collect + args.metrics)
        rec.update(status='running', start=now())
        save(folder, rec)
        clock = time.monotonic()
        code, stopped = execute([a.replace('{run_dir}', folder) for a in args.command], folder, not args.queued_run)
        rec.update(end=now(), duration_seconds=round(time.monotonic() - clock, 3), exit_code=code)
        if code < 0:                             # killed by a signal: use the shell's convention
            rec.update(exit_code=128 - code, signal=signal.Signals(-code).name)
        if stopped:
            rec['signal'] = signal.Signals(stopped).name
        rec['status'] = 'interrupted' if stopped else 'failed' if code else 'finished'
        save(folder, rec)                        # before collecting, so a problem there cannot lose the outcome
        rec['collected'] = collect(folder, args, before)
        save(folder, rec)
    except (Exception, KeyboardInterrupt) as e:
        if rec['status'] in ('queued', 'running'):
            rec['status'] = 'failed'
        rec['note'] = 'run.py: %s: %s' % (type(e).__name__, e)
        save(folder, rec)
        warn(rec['note'])
        return rec['exit_code'] or 1
    warn('%s, exit code %s: %s' % (rec['status'], rec['exit_code'], os.path.relpath(folder)))
    return rec['exit_code']


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
