#!/usr/bin/env python3
"""Build the research dashboard: python tools/dashboard.py, then open dashboard/index.html.

It reads GOAL.md, METHODS.md, experiments/*/README.md and the run records, and writes static pages. It changes nothing
else, runs no research code and contacts nothing. experiments/example/ is skipped.

Commands, logs, notes, configuration, untracked file names and working directories are never put on a page. Common
key formats and home directories in your own text are hidden. Read the pages before sharing them all the same.

Needs one package: pip install -r tools/requirements.txt
Formulas between $...$ or $$...$$ are typeset by the bundled KaTeX (tools/katex/), without a network connection.
"""
import datetime
import fnmatch
import html
import json
import os
import re
import shutil
import sys
import tempfile

try:
    import mistune
    if not mistune.__version__.startswith('3.'):
        raise ImportError
except ImportError:
    sys.exit('dashboard.py needs mistune 3: pip install -r tools/requirements.txt')

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
IMAGES = ('.svg', '.png', '.jpg', '.jpeg', '.webp', '.gif')
MARK = '<meta name="generator" content="research dashboard">'
NOW = datetime.datetime.now(datetime.timezone.utc)
SECRET = re.compile(
    r'\b(?:sk-[\w-]{20,}|hf_\w{30,}|gh[pousr]_\w{30,}|github_pat_\w{40,}|xox[abprs]-[\w-]{10,}|AKIA[0-9A-Z]{16}|AIza[\w-]{35})'
    r'|-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)'
    r'|(?<![\w.:/])/(?:home|Users|root)/[^\s"\'<>)`]*'
    r'|' + '|'.join(re.escape(p) + r'[^\s"\'<>)`]*' for p in {ROOT, os.path.expanduser('~')} if len(p) > 1), re.S)
warnings = []


def warn(text):
    warnings.append(text)
    print('dashboard.py: ' + text, file=sys.stderr)


def esc(text):
    return html.escape(str(text), quote=True)


def plural(n, word):
    return '%d %s%s' % (n, word, '' if n == 1 else 's')


def slug(text):
    """The anchor GitHub gives a heading, so the same links work in both places."""
    return re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', re.sub(r'[`*]', '', text)).strip().lower())


def pieces(text, end, formula=r'\$\$.+?\$\$|\$[^$]+\$'):
    """Split text after each match of end, leaving formulas whole."""
    kept = []
    text = re.sub(formula, lambda m: kept.append(m.group(0)) or '\0%d\0' % (len(kept) - 1), text, flags=re.S)
    return [re.sub(r'\0(\d+)\0', lambda m: kept[int(m.group(1))], part) for part in re.split(end, text)]


# ---------------------------------------------------------------- Markdown

class Html(mistune.HTMLRenderer):
    """Renders a trusted subset: raw HTML is shown as text, except folds and a few inline tags."""
    page = None

    def _raw(self, text):
        return re.sub(r'&lt;(/?(?:details|summary|br|sub|sup|kbd)|details open)\s*/?&gt;', r'<\1>', esc(text))

    def block_html(self, text):
        return self._raw(text) + '\n'

    def inline_html(self, text):
        return self._raw(text)

    def link(self, text, url, title=None):
        url = self.page.resolve(url)
        if not url:
            return text
        away = ' target="_blank" rel="noopener"' if re.match('https?:', url) else ''
        return '<a href="%s"%s>%s</a>' % (esc(url), away, text)

    def image(self, text, url, title=None):
        src = self.page.image(url)
        if src:
            return '<img src="%s" alt="%s">' % (esc(src), esc(text))
        return '<span class="missing">Planned: %s</span>' % esc(text)

    def heading(self, text, level, **attrs):
        return super().heading(text, level, id=self.page.anchor(html.unescape(re.sub(r'<[^>]+>', '', text))))

    def block_math(self, text):
        return '<div class="tex" data-display>%s</div>\n' % esc(text)

    def block_code(self, code, info=None):
        return self.block_math(code.strip()) if (info or '').strip() == 'math' else super().block_code(code, info)

    def display_math(self, text):
        return '<span class="tex" data-display>%s</span>' % esc(text)

    def inline_math(self, text):
        return '<span class="tex">%s</span>' % esc(text)


def math(md):
    def parse(kind, group):
        def add(_, m, state):
            state.append_token({'type': kind, 'raw': m.group(group).strip()})
            return m.end()
        return add
    md.block.register('block_math', r'^ {0,3}\$\$(?P<display_tex>[\s\S]+?)\$\$[ \t]*$', parse('block_math', 'display_tex'), before='list')
    md.inline.register('display_math', r'\$\$(?P<wide_tex>[^$]+?)\$\$', parse('display_math', 'wide_tex'), before='link')
    md.inline.register('inline_math', r'\$(?!\s)(?P<line_tex>[^$\n]+?)(?<!\s)\$(?!\d)', parse('inline_math', 'line_tex'), before='link')


RENDER = Html(escape=False)
MARKDOWN = mistune.create_markdown(renderer=RENDER, plugins=['table', 'strikethrough', math])


class Page:
    """One source file: its text without comments, and the figures and links found while rendering it."""

    def __init__(self, path, name, project):
        self.dir, self.name, self.project = os.path.dirname(path), name, project
        self.title, self.sections, self.figures, self.code = '', {}, [], []
        self.linked, self.anchors = set(), {}
        try:
            with open(path, encoding='utf-8') as f:
                text = f.read().replace('\r\n', '\n')
        except OSError:
            text = ''
        text, hidden = SECRET.subn('[hidden]', text)
        if hidden:
            warn('%s: hid %s that looked like a key or a private path' % (os.path.relpath(path, ROOT), plural(hidden, 'item')))
        # Drop comments and set code blocks aside, so that nothing inside them is taken for structure.
        text = re.sub(r'<!--.*?-->|^(`{3,}|~{3,})[^\n]*\n.*?^\1[^\n]*$|`[^`\n]+`', self._aside, text, flags=re.S | re.M)
        self.intro = ''
        parts = re.split(r'^(#{1,2})[ \t]+(.+?)[ \t#]*$', text, flags=re.M)
        self.intro = parts[0]
        for level, head, body in zip(parts[1::3], parts[2::3], parts[3::3]):
            if level == '#' and not self.title:
                self.title, self.intro = head, body
            else:
                self.sections[head] = self.sections.get(head, '') + body

    def _aside(self, m):
        if m.group(0).startswith('<!--'):
            return ''
        if not m.group(1):
            return m.group(0)
        self.code.append(m.group(0))
        return 'CODEBLOCK%dX' % (len(self.code) - 1)

    def take(self, name):
        for key in list(self.sections):
            if key.strip().lower() == name:
                return self.sections.pop(key).strip()
        return ''

    def anchor(self, heading):
        """The id of a heading, numbered like GitHub's when the same heading comes again."""
        base = slug(heading)
        n = self.anchors[base] = self.anchors.get(base, -1) + 1
        return ('m-' if self.name == 'METHODS.md' else '') + base + ('-%d' % n if n else '')

    def find_runs(self, patterns):
        """The runs these labels match, and the exact labels that match none: (runs, [(experiment, label)])."""
        runs, unstarted = [], []
        for pattern in filter(None, (p.strip(' `') for p in patterns.split(','))):
            exp, _, label = pattern.rpartition(':')
            found = [r for r in self.project.runs.get(exp or self.name, []) if fnmatch.fnmatchcase(r.label, label)]
            runs += [r for r in found if r not in runs]
            if not found and '*' not in label:
                unstarted.append((exp or self.name, label))
        return runs, unstarted

    def html(self, text):
        """Render Markdown, turning each image that is followed by a figure list into a figure."""
        if len(re.findall(r'<details\b', text)) != text.count('</details>'):
            warn('%s: a <details> fold is not closed; its tags are ignored' % self.name)
            text = re.sub(r'</?(details|summary)[^>]*>', '', text)

        def figure(m):
            self.figures.append(Figure(self, m.group(1), m.group(2), m.group(3)))
            return '\n\nFIGURE%dX\n\n' % (len(self.figures) - 1)
        text = re.sub(r'^!\[([^\]\n]*)\]\(([^)\s]+)\)[ \t]*\n\n?((?:- (?:x|y|series|runs|caption):[^\n]*\n?(?:[ \t]+\S[^\n]*\n?)*)+)',
                      figure, text + '\n', flags=re.M)
        text = re.sub(r'CODEBLOCK(\d+)X', lambda m: self.code[int(m.group(1))], text)
        RENDER.page = self
        out = MARKDOWN(text)
        return re.sub(r'<p>FIGURE(\d+)X</p>', lambda m: self.figures[int(m.group(1))].html(), out)

    def line(self, text):
        """Render a single line without the paragraph around it."""
        return re.sub(r'^<p>|</p>\s*$', '', self.html(text).strip()) if text else ''

    def resolve(self, url):
        """Where a link leads in the dashboard. Links to other project files are dropped, since they are not copied."""
        if re.match(r'(https?|mailto):', url, re.I):
            return url
        path, _, anchor = url.partition('#')
        if re.match(r'\w+:', url) or path.startswith('/'):
            return None
        target = os.path.normpath(os.path.join(self.dir, path)) if path else None
        if target is None:
            return '#' + ('m-' if self.name == 'METHODS.md' else '') + anchor
        rel = os.path.relpath(target, ROOT).split(os.sep)
        if rel == ['METHODS.md']:
            self.linked.add(('method', anchor))
            return 'index.html#' + ('m-' + anchor if anchor else 'methods')
        if rel == ['GOAL.md']:
            return 'index.html'
        if rel[0] == 'experiments' and len(rel) in (2, 3) and rel[-1] in (rel[1], 'README.md') and rel[1] in self.project.names:
            self.linked.add(('experiment', rel[1]))
            return page_name(rel[1]) + ('#' + anchor if anchor else '')
        return None

    def image(self, url):
        """Copy an image next to the pages, if it exists inside the project. Return its address there."""
        source = os.path.realpath(os.path.join(self.dir, url))
        if re.match(r'\w+:', url) or not source.startswith(os.path.realpath(ROOT) + os.sep):
            warn('%s: only images inside the project are shown: %s' % (self.name, os.path.basename(url)))
            return None
        if not source.lower().endswith(IMAGES) or not os.path.isfile(source):
            return None
        return self.project.copy(source, self.name)


class Figure:
    """An image and the plan written under it. The plan stands in for the image until it exists."""

    def __init__(self, page, title, url, plan):
        self.page, self.title, self.url = page, title, url
        plan = re.sub(r'\n[ \t]+', ' ', plan)
        self.plan = {k: re.sub(r'^\[(.*)\]$', r'\1', v.strip()) for k, v in re.findall(r'^- (\w+):(.*)$', plan, flags=re.M)}
        self.number, self.id = len(page.figures) + 1, 'figure-%d' % (len(page.figures) + 1)
        self.src = page.image(url)
        self.runs, self.unstarted = page.find_runs(self.plan.get('runs', ''))

    def state(self):
        """(word, explanation), worked out from the image and the runs."""
        # An attempt that was retried no longer decides anything.
        live = [r for r in self.runs if not r.retried]
        count = {s: sum(r.status == s for r in live) for s in ('running', 'queued', 'finished')}
        done, progress = count['finished'], tally(self.runs, self.unstarted)
        if self.src:
            if 'runs' not in self.plan:
                return None, ''
            if not self.runs:
                return 'No matching run records', ''
            if count['running'] or count['queued'] or self.unstarted:
                return 'Partial', progress
            made = os.path.getmtime(os.path.join(self.page.dir, self.url))
            if any(r.status == 'finished' and r.end and r.end.timestamp() > made + 1 for r in live):
                return 'May be out of date', 'A run finished after this figure was made'
            return None, ''
        for word in ('running', 'queued'):
            if count[word]:
                return word.capitalize(), progress
        if done:
            return ('Planned', progress) if self.unstarted else ('Ready to plot', progress)
        return ('Runs did not finish', progress) if live and not self.unstarted else ('Planned', progress)

    def blank(self, word, why):
        """Empty axes with the planned labels."""
        names = [s.strip(' `') for s in pieces(self.plan.get('series', ''), ',') if s.strip(' `')]
        label = lambda key: self.page.line(self.plan.get(key, ''))
        colours, legend = iter(('ours', 'ink', 'blue', 'soft')), ''
        for name in names:
            kind = 'ref' if re.search(r'baseline|reference|control', name, re.I) else next(colours, 'soft')
            legend += '<span><i class="sw %s"></i><span>%s</span></span>' % (kind, self.page.line(name))
        return ('%s<div class="blank" role="img" aria-label="%s: axes only"><span class="y%s"><span>%s</span></span><div class="plot">'
                '<b>%s</b><small>%s</small></div><span class="x">%s</span></div>') % (
                    '<div class="legend">%s</div>' % legend if legend else '', esc(word), ' formula' if 'class="tex"' in label('y') else '', label('y'),
                    esc(word), esc(why), label('x'))

    def html(self):
        word, why = self.state()
        out = '<figure class="viz" id="%s"><h4>%s</h4>' % (self.id, self.page.line(self.title))
        if self.src:
            out += '<img src="%s" alt="%s">' % (esc(self.src), esc(self.title))
            if word:
                out += '<p class="fig-note">%s</p>' % esc(word + ('. ' + why if why else ''))
        else:
            out += self.blank(word, why)
        caption = self.page.line(self.plan.get('caption', ''))
        return out + '<figcaption>Figure %d.%s</figcaption></figure>\n' % (self.number, ' ' + caption if caption else '')


# ---------------------------------------------------------------- runs

def when(text):
    try:
        return datetime.datetime.strptime(text, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError):
        return None


def day(t, year=False):
    return '%s %d%s' % (t.strftime('%b'), t.day, t.strftime(', %Y') if year else '')


def span(runs):
    """The dates of these runs: Dec 15 – Dec 28, 2026."""
    times = sorted(t for r in runs for t in (r.start, r.end) if t)
    if not times:
        return ''
    a, b = times[0], times[-1]
    return day(b, True) if a.date() == b.date() else '%s – %s' % (day(a, a.year != b.year), day(b, True))


def length(seconds):
    if seconds < 60:
        return '%.2g s' % seconds if seconds < 10 else '%d s' % seconds
    return '%d min' % round(seconds / 60) if seconds < 5400 else '%.1f h' % (seconds / 3600)


class Run:
    def __init__(self, folder, rec):
        text = lambda key: SECRET.sub('[hidden]', str(rec[key])) if rec.get(key) is not None else None
        self.id = os.path.basename(folder)
        self.exp = os.path.basename(os.path.dirname(os.path.dirname(folder)))
        self.label, self.status = text('label') or self.id, str(rec.get('status') or 'unknown')
        if rec.get('status') is None and rec.get('exit_code') is not None:       # a record written by hand
            self.status = 'failed' if rec['exit_code'] else 'finished'
        self.start, self.end, self.submitted = when(rec.get('start')), when(rec.get('end')), when(rec.get('submitted'))
        self.exit, self.signal, self.retry_of = rec.get('exit_code'), text('signal'), rec.get('retry_of')
        self.seconds = rec.get('duration_seconds')
        if not isinstance(self.seconds, (int, float)):
            self.seconds = (self.end - self.start).total_seconds() if self.start and self.end else None
        self.open = self.status in ('running', 'queued')
        commit = text('commit')
        self.commit = commit[:7] + ('*' if rec.get('uncommitted') else '') if commit else ''
        dev = rec.get('devices')
        if isinstance(dev, str):
            m = re.match(r'(\d+)\s*x\s*(.+)$', dev)
            dev = {'count': int(m.group(1)), 'type': m.group(2)} if m else {'count': 0, 'type': 'CPU'} if dev.lower() == 'cpu' else None
        self.count, self.type = (dev.get('count'), str(dev.get('type'))) if isinstance(dev, dict) else (None, None)
        if not isinstance(self.count, (int, float)) or self.count < 0:
            self.count = None
        self.type = self.type and re.sub(r'^(NVIDIA|Tesla)\s+', '', self.type)
        self.metrics, self.quiet = [], None
        self.retried = False                     # set once every run is loaded
        try:
            with open(os.path.join(folder, 'metrics.json')) as f:
                found = json.load(f)
            self.metrics = [(SECRET.sub('[hidden]', k), v) for k, v in found.items()
                            if isinstance(v, (int, float)) and not isinstance(v, bool)][:3]
        except (OSError, ValueError, AttributeError):
            pass
        if self.status == 'running':
            try:
                self.quiet = NOW.timestamp() - os.path.getmtime(os.path.join(folder, 'console.txt'))
            except OSError:
                pass

    def state(self):
        if self.status == 'running':
            return 'Running', 'recorded; last output %s before this page was built' % length(max(0, self.quiet)) if self.quiet is not None else 'recorded'
        if self.status == 'queued':
            return 'Queued', 'recorded when it was submitted'
        if self.status == 'failed':
            return 'Failed', self.signal or ('exit code %s' % self.exit if self.exit is not None else 'did not start')
        return self.status.capitalize(), self.signal or ''


def tally(runs, planned=(), new=None):
    """How many runs there are and how they stand. The same words are used for figures, questions and the record."""
    if not runs:
        return '%s, %s submitted' % (plural(len(planned), 'planned run'), 'none' if len(planned) > 1 else 'not') if planned else 'no runs yet'
    count = {}
    for r in runs:
        key = r.status + (' and retried' if r.retried else '')
        count[key] = count.get(key, 0) + 1
    order = ['finished', 'running', 'queued', 'failed', 'interrupted']
    text = plural(len(runs), 'run') + (', %d new' % new if new is not None else '')
    if set(count) != {'finished'}:
        text += ': ' + ', '.join('%d %s' % (count[k], k) for k in sorted(count, key=lambda k: (order + [k]).index(k)))
    return text + ('; %s not submitted' % plural(len(planned), 'planned run') if planned else '')


def cost(runs):
    """What these runs used. Anything unknown is named, not counted as zero."""
    hours, cpu, unknown = {}, 0, 0
    for r in runs:
        if r.open:
            continue
        elif r.seconds is None or r.count is None:
            unknown += 1
        elif r.count == 0:
            cpu += r.seconds
        else:
            hours[r.type] = hours.get(r.type, 0) + r.count * r.seconds / 3600
    show = lambda v: '{:,.0f}'.format(v) if v >= 100 else '%.2g' % v if v < 10 else '%.0f' % v
    parts = ['%s %s-hours' % (show(v), k) for k, v in sorted(hours.items())] + ([length(cpu) + ' on CPU'] if cpu else [])
    parts += ['%s of unknown cost' % plural(unknown, 'run')] if unknown else []
    return ', '.join(parts)


def run_table(runs, exp, figures, home=None, question=None, planned=()):
    """One row per attempt, grouped by label, then the planned runs that were never submitted."""
    groups, out = {}, ''
    for r in runs:
        groups.setdefault((r.exp, r.label), []).append(r)
    for (owner, label), rows in groups.items():
        origin = '' if owner == exp else '<small>from <a href="%s">%s</a></small>' % (page_name(owner), esc(owner))
        if len(rows) > 1:
            out += '<tr class="group"><td colspan="7"><b>%s</b> %s attempts%s</td></tr>' % (esc(label), len(rows), origin)
        for n, r in enumerate(sorted(rows, key=lambda r: r.id), 1):
            used = [f for f in figures if r in f.runs]
            name = '<b>%s</b>' % esc(label) if len(rows) == 1 else 'attempt %d%s' % (n, ', a retry' if r.retry_of else '')
            name += ''.join(', %s %.4g' % (esc(k), v) for k, v in r.metrics) + (origin if len(rows) == 1 else '')
            if home and home.get(r) not in (None, question):
                name += '<small>new in question %d</small>' % home[r].number
            word, why = r.state()
            stamp = lambda t, last=None: t.strftime('%H:%M' if last and last.date() == t.date() else '%m-%d %H:%M')
            time = ('%s → %s' % (stamp(r.start), stamp(r.end, r.start) if r.end else '?' if not r.open else 'now') if r.start
                    else 'submitted ' + stamp(r.submitted) if r.submitted else '')
            dev = 'CPU' if r.count == 0 else '%s %s' % (r.count, r.type) if r.count else '' if r.open else 'unknown'
            out += ('<tr data-figures="%s"><td class="run"><i class="dot %s"></i><span>%s</span></td><td data-l="Devices">%s</td>'
                    '<td class="n" data-l="Length">%s</td><td data-l="Time">%s</td><td data-l="Figures">%s</td>'
                    '<td data-l="Code">%s</td><td class="state %s" title="%s">%s%s</td></tr>') % (
                        ' '.join(str(f.number) for f in used), esc(r.status), name, esc(dev),
                        length(r.seconds) if r.seconds is not None else '' if r.open else 'unknown', time,
                        ', '.join('<a href="#%s">%d</a>' % (f.id, f.number) for f in used),
                        '<code>%s</code>' % esc(r.commit) if r.commit else '', esc(r.status), esc(why), word,
                        '<small>%s</small>' % esc(why) if why and r.status != 'finished' else '')
    for key in planned:
        used = [f for f in figures if key in f.unstarted]
        out += ('<tr data-figures="%s"><td class="run"><i class="dot planned"></i><span><b>%s</b>%s</span></td><td></td><td></td><td></td>'
                '<td data-l="Figures">%s</td><td></td><td class="state">Not submitted</td></tr>') % (
                    ' '.join(str(f.number) for f in used), esc(key[1]), '' if key[0] == exp else '<small>from %s</small>' % esc(key[0]),
                    ', '.join('<a href="#%s">%d</a>' % (f.id, f.number) for f in used))
    return ('<div class="scroll"><table class="runs"><thead><tr><th>Run</th><th>Devices</th><th class="n">Length</th><th>Time (UTC)</th>'
            '<th>Figures</th><th>Code</th><th>Status</th></tr></thead><tbody>%s</tbody></table></div>') % out


# ---------------------------------------------------------------- experiments

def page_name(name):
    return ('experiment-index' if name == 'index' else name) + '.html'


def field(text, name):
    """Take a 'Name: value' paragraph out of the text. Return its value and the rest."""
    m = re.search(r'^%s:[ \t]*(.*?)(?=\n[ \t]*\n|\Z)' % name, text, flags=re.M | re.S)
    if not m:
        return '', text
    value = m.group(1).strip()
    return '' if re.match(r'\[[^\]]*\]$', value) else value, text[:m.start()] + text[m.end():]


class Question:
    def __init__(self, page, number, title, body):
        self.number, self.title = number, page.line(title)
        self.id, self.anchor = 'question-%d' % number, page.anchor(title)
        self.state, self.answer = 'testing', ''
        m = re.search(r'^\*\*(answer|so far)\s*(\(ready for review\))?\s*[.:]?\*\*[.:]?[ \t]*(.*?)(?=\n[ \t]*\n|\Z)', body,
                      flags=re.I | re.M | re.S)
        if m and m.group(3).strip():
            self.state = 'answered' if m.group(1).lower() == 'answer' else 'review' if m.group(2) else 'testing'
            self.answer = page.line(' '.join(m.group(3).split()))
            body = body[:m.start()] + body[m.end():]
        self.decide, body = field(body, 'Decide')
        self.budget, body = field(body, 'Cost')
        self.decide, self.budget = page.line(self.decide), page.line(self.budget)
        labels, rest = field(body, 'Runs')       # for a table or a number; a figure lists its own
        labels = re.sub(r'\s+', ' ', labels)
        if all(re.match(r'`[^`\s]+`$|(?=.*[A-Za-z*])[\w.*:-]+$', p.strip()) for p in labels.split(',')) or not labels:
            body = rest
        else:
            labels = ''                          # a sentence that happens to start with "Runs:"
        first = len(page.figures)
        self.body = page.html(body)
        self.figures = page.figures[first:]
        self.runs, self.planned = page.find_runs(labels)      # planned: named here or by a figure, never submitted
        for f in self.figures:
            self.runs += [r for r in f.runs if r not in self.runs]
            self.planned += [p for p in f.unstarted if p not in self.planned]
        self.fresh, self.fresh_planned = [], []

    def clause(self):
        """The first clause of the answer, for the map; the whole sentence if the clause is only a word or two."""
        text = re.sub(r'<(?!span class="tex"|/span)[^>]+>', '', self.answer).replace(' data-display>', '>')
        for end in ('[:.;]', '[.;]', '[.]'):
            first = pieces(text, end + r'(?=\s|$)', r'<span class="tex">.*?</span>')[0]
            if len(re.sub('<[^>]+>', '', first).split()) > 5:
                return first.rstrip('.') + '.'
        return text

    def word(self):
        return {'answered': 'Answered', 'review': 'Ready for review', 'testing': 'Testing'}[self.state]

    def date(self):
        times = [r.start or r.submitted for r in self.fresh if r.start or r.submitted]
        return day(min(times)) if times else ''


class Experiment:
    def __init__(self, name, project):
        self.name, self.own = name, project.runs[name]
        page = self.page = Page(os.path.join(ROOT, 'experiments', name, 'README.md'), name, project)
        self.title = page.line(page.title or name)
        self.plain = re.sub(r'<[^>]+>', '', self.title)
        self.serves, intro = field(page.intro, 'Serves')
        self.serves = page.line(self.serves)
        self.setup = page.html(intro + '\n\n' + page.take('setup'))
        parts = re.split(r'^###[ \t]+(.+?)[ \t#]*$', page.take('questions'), flags=re.M)
        self.lead = page.html(parts[0])
        self.questions = [Question(page, i, t, b) for i, (t, b) in enumerate(zip(parts[1::2], parts[2::2]), 1)]
        self.takeaways, self.related = page.html(page.take('takeaways')), page.html(page.take('related work'))
        pilots = page.take('pilots')
        self.pilots = [page.line(t) for t in re.findall(r'^###[ \t]+(.+?)[ \t#]*$', pilots, flags=re.M)]
        self.history = re.sub(r'<h3 id="(([a-z]{1,3}\d+[a-z]?)-[^"]*)">', self.short_link, page.html(pilots))
        self.rest = [(h, page.html(b)) for h, b in page.sections.items() if b.strip()]
        self.home = {}                           # each run is new in the first question that uses it
        for q in self.questions:
            for r in q.runs:
                if r not in self.home:
                    self.home[r] = q
                    if r.exp == name:            # another experiment's runs are counted there
                        q.fresh.append(r)
            for p in q.planned:
                if p[0] == name and not any(p in other.fresh_planned for other in self.questions):
                    q.fresh_planned.append(p)
        self.other = [r for r in self.own if r not in self.home]

    def short_link(self, m):
        """Let #p07 lead to the pilot whatever its title becomes. A repeated number leads to the first."""
        if m.group(2) in self.page.anchors:
            return m.group(0)
        self.page.anchors[m.group(2)] = 0
        return m.group(0) + '<span id="%s"></span>' % m.group(2)

    def counts(self):
        n = {s: sum(q.state == s for q in self.questions) for s in ('answered', 'review', 'testing')}
        if not self.questions:
            return 'No questions yet'
        if not self.own and n['testing'] == len(self.questions):
            return plural(len(self.questions), 'question') + ', not started'
        return ', '.join([plural(len(self.questions), 'question')] + ['%d %s' % (n[k], w) for k, w in (
            ('answered', 'answered'), ('review', 'ready for review'), ('testing', 'testing')) if n[k]])

    def html(self):
        toc, body = [], ''

        def section(ident, title, content, sub=''):
            nonlocal body
            if content.strip():
                toc.append('<li><a href="#%s">%s</a>%s</li>' % (ident, title, sub))
                body += '<section id="%s"><h2>%s</h2>\n%s</section>\n' % (ident, title, content)
        section('setup', 'Setup', self.setup)
        section('questions', 'Questions', question_map(self.questions))
        section('experiments', 'Experiments', self.lead + ''.join(map(self.question, self.questions)), '<ol>%s</ol>' % ''.join(
            '<li><a href="#%s"><i class="dot q-%s"></i>%s</a></li>' % (q.id, q.state, q.title) for q in self.questions))
        section('takeaways', 'Takeaways', self.takeaways)
        section('related', 'Related work', self.related)
        for head, content in self.rest:
            section(slug(head), self.page.line(head), content)
        if self.history.strip():
            section('pilots', 'Pilots', '<details class="record pilots"><summary><span class="no"></span><span class="t">%s</span><small>%s</small></summary>%s</details>' % (
                plural(len(self.pilots), 'pilot') + ', in the order they were done' if self.pilots else 'History',
                'latest: ' + re.sub(r'</?a\b[^>]*>', '', self.pilots[-1]) if self.pilots else '', self.history))
        section('record', 'Experiment record', self.record())
        stand = re.match(r'\s*<p>(.*?)</p>', self.takeaways, re.S)
        head = '<p class="crumb"><a href="index.html#experiments-list">Experiments</a> <span>›</span> <span>%s</span></p>' % self.title
        head += '<p class="eyebrow">%s</p><h1>%s</h1>' % (span(self.own) or 'Not started', self.title)
        head += '<p class="standfirst">%s</p>' % stand.group(1) if stand else ''
        head += '<p class="byline">Roadmap: %s</p>' % self.serves if self.serves else ''
        return layout(self.plain, head, toc, body, 'Experiments')

    def question(self, q):
        out = '<article class="question" id="%s"><p class="no">Question %d</p><h3 id="%s"><span class="tag q-%s">%s</span>%s</h3>' % (
            q.id, q.number, esc(q.anchor), q.state, q.word(), q.title)
        if q.answer:
            out += '<p class="answer">%s%s</p>' % ('' if q.state == 'answered' else '<b>So far:</b> ', q.answer)
        plan = ''.join('<p><b>%s</b> %s</p>' % p for p in (('What would decide it:', q.decide), ('Expected cost:', q.budget)) if p[1])
        if plan and q.state != 'answered':
            out, plan = out + '<div class="plan">%s</div>' % plan, ''
        out += q.body
        if plan:
            out += '<details><summary>How it was decided</summary>%s</details>' % plan
        if q.runs:
            bar = ''
            if len(q.figures) > 1:
                bar = '<div class="filter" hidden>Show the runs of<button data-figure="" aria-pressed="true">all figures</button>%s</div>' % ''.join(
                    '<button data-figure="%d" aria-pressed="false">Figure %d</button>' % (f.number, f.number) for f in q.figures)
            order = q.fresh + [r for r in q.runs if r not in q.fresh]
            out += '<details class="behind"><summary><span>Runs behind this question</span><small>%s</small></summary>%s%s</details>' % (
                tally(q.runs, q.planned, len(q.fresh)), bar, run_table(order, self.name, self.page.figures, self.home, q, q.planned))
        return out + '</article>\n'

    def record(self):
        if not self.own:
            return ''
        def both(runs, planned=()):
            stand, used = tally(runs, planned), cost(runs)
            return stand + ('; ' if ':' in stand or ';' in stand else ', ') + used if used else stand
        fold = lambda no, title, runs, planned=(): (
            '<details class="record"><summary><span class="no">%s</span><span class="t">%s</span><small>%s</small></summary>%s</details>' % (
                no, title, both(runs, planned), run_table(runs, self.name, self.page.figures, planned=planned)))
        out = ''.join(fold(q.number, q.title, q.fresh, q.fresh_planned) for q in self.questions if q.fresh or q.fresh_planned)
        out += fold('', 'Runs not behind any question', self.other) if self.other else ''
        used = [r for r in self.own if r in self.home]
        out += '<p class="cost">Behind the questions, ' + both(used, [p for q in self.questions for p in q.fresh_planned])
        out += '<br>Other runs, ' + both(self.other) if self.other else ''
        out += '</p>'
        notes = []
        if any(r.open for r in self.own):
            notes.append('Running and queued are as recorded. They were not checked against the machine or the scheduler.')
        if any(r.commit.endswith('*') for r in self.own):
            notes.append('* The code had uncommitted changes, or new files were present.')
        return out + ''.join('<p class="note">%s</p>' % n for n in notes)


def question_map(questions):
    out = ''
    for q in questions:
        if q.state == 'answered':
            say = q.clause()
        else:
            say = '<em>%s</em>%s' % (q.word(), ' So far: ' + q.clause() if q.answer else '' if q.runs else ' <span class="none">No runs yet</span>')
        out += '<li class="q-%s"><a href="#%s"><span class="no">%d</span><span class="tx"><b>%s</b><span>%s</span></span><time>%s</time></a></li>' % (
            q.state, q.id, q.number, re.sub(r'</?a\b[^>]*>', '', q.title), say, q.date())
    return '<ol class="map">%s</ol>' % out if out else ''


# ---------------------------------------------------------------- overview

class Project:
    def __init__(self, out):
        self.out, self.copied = out, {}
        base = os.path.join(ROOT, 'experiments')
        found = sorted(os.listdir(base)) if os.path.isdir(base) else []
        self.names = [n for n in found if n != 'example' and not n.startswith('.') and os.path.isfile(os.path.join(base, n, 'README.md'))]
        self.runs = {n: self.load(os.path.join(base, n, 'runs'), n) for n in self.names}
        for runs in self.runs.values():
            again = {r.retry_of for r in runs}
            for r in runs:
                r.retried = r.id in again
        self.experiments = [Experiment(n, self) for n in self.names]
        # Most recent work first; experiments that have not started come last.
        self.experiments.sort(key=lambda e: max([r.start.timestamp() for r in e.own if r.start] or [0]), reverse=True)
        self.goal = Page(os.path.join(ROOT, 'GOAL.md'), 'GOAL.md', self)
        self.methods = Page(os.path.join(ROOT, 'METHODS.md'), 'METHODS.md', self)
        self.title = Page(os.path.join(ROOT, 'README.md'), 'README.md', self).title or os.path.basename(ROOT)

    def load(self, folder, name):
        runs = []
        for run in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            path = os.path.join(folder, run)
            if not os.path.isdir(path):
                continue
            try:
                with open(os.path.join(path, 'run.json')) as f:
                    runs.append(Run(path, json.load(f)))
            except (OSError, ValueError, AttributeError, TypeError) as e:
                warn('%s: run %s has no readable run.json and is not counted (%s)' % (name, run, type(e).__name__))
        return runs

    def copy(self, source, name):
        """Copy an image once, under a name that cannot clash."""
        if source not in self.copied:
            target = 'images/%s-%d-%s' % (slug(name), len(self.copied) + 1, re.sub(r'[^\w.-]', '-', os.path.basename(source)))
            os.makedirs(os.path.join(self.out, 'images'), exist_ok=True)
            with open(source, 'rb') as f:
                data = f.read()
            if source.lower().endswith('.svg'):
                data = SECRET.sub('[hidden]', data.decode('utf-8', 'replace')).encode()
            with open(os.path.join(self.out, target), 'wb') as f:
                f.write(data)
            self.copied[source] = target
        return self.copied[source]

    def roadmap(self, text):
        """The checklist as numbered steps, each with the state of the experiments it links to."""
        items = re.findall(r'^[-*] \[([ xX])\][ \t]+(.*?)(?=^[-*] |\n[ \t]*\n|\Z)', text + '\n', flags=re.M | re.S)
        if not items:
            return self.goal.html(text), ''
        by_name, out, reached = {e.name: e for e in self.experiments}, '', False
        for n, (tick, step) in enumerate(items, 1):
            before, self.goal.linked = self.goal.linked, set()
            step = self.goal.line(' '.join(step.split()))
            linked = [by_name[x] for kind, x in sorted(self.goal.linked) if kind == 'experiment']
            self.goal.linked |= before
            state = 'Done' if tick != ' ' else 'Later' if reached else 'Next'
            reached = reached or tick == ' '
            out += '<li class="%s"><div><span class="no">%d</span><span class="tx"><b>%s</b>%s</span><time>%s</time></div></li>' % (
                state.lower(), n, step, ''.join('<span>%s</span>' % e.counts() for e in linked), state)
        done = sum(t != ' ' for t, _ in items)
        return '<ol class="map steps">%s</ol>' % out, '%d of %s done' % (done, plural(len(items), 'roadmap step'))

    def method_tree(self):
        """Methods as a family tree: each variant under the one it came from."""
        entries, kids = {}, {}
        for head, body in self.methods.sections.items():
            info = dict((k.lower(), v.strip()) for k, v in re.findall(r'^- (Status|Parent):[ \t]*(.*)$', body, flags=re.M))
            body = re.sub(r'^- (Status|Parent):.*\n?', '', body, flags=re.M)
            m = re.search(r'\(#([^)]+)\)', info.get('parent', ''))
            entries[slug(head)] = (head, info.get('status', ''), m.group(1) if m else None, body)
        for key, (head, _, parent, _) in entries.items():
            if parent and parent not in entries:
                warn('METHODS.md: %s names a parent that is not in the file' % head)
            seen, up = {key}, parent
            while up in entries and up not in seen:
                seen.add(up)
                up = entries[up][2]
            kids.setdefault(parent if parent in entries and up not in entries else None, []).append(key)

        def branch(key):
            head, status, _, body = entries[key]
            change = re.search(r'^\*\*(?:Change from parent|Idea)\.\*\*[ \t]*(.*?)(?=\n[ \t]*\n|\Z)', re.sub(
                r'(?s)^(.*?)(\*\*Change from parent\.\*\*.*)$', r'\2', body), flags=re.M | re.S)
            line = pieces(' '.join(change.group(1).split()), r'(?<=[.])(?=\s|$)')[0] if change else ''
            used = [e for e in self.experiments if ('method', key) in e.page.linked]
            use = '<p class="note">Used in %s</p>' % ', '.join('<a href="%s">%s</a>' % (page_name(e.name), e.title) for e in used) if used else ''
            return '<li><details id="m-%s"><summary><span class="tx"><b>%s</b><span>%s</span></span><small>%s</small></summary><div class="inner">%s%s</div></details>%s</li>' % (
                key, self.methods.line(head), self.methods.line(line), esc(status), self.methods.html(body), use,
                '<ul>%s</ul>' % ''.join(map(branch, kids[key])) if key in kids else '')
        return '<ul class="methods">%s</ul>' % ''.join(map(branch, kids.get(None, []))) if entries else '<p class="note">No methods yet.</p>'

    def index(self):
        out = ''
        linked = {x for kind, x in self.goal.linked if kind == 'experiment'}
        for e in self.experiments:
            image = next((f for f in e.page.figures if f.src), None)
            thumb = '<img src="%s" alt="">' % esc(image.src) if image else '<span class="axes"></span>'
            last = next((q for q in reversed(e.questions) if q.state == 'answered'), None)
            meta = [span(e.own) or 'Not started'] + ([] if e.serves or e.name in linked else ['Not on the roadmap'])
            out += '<li><a class="thumb" href="{0}" tabindex="-1" aria-hidden="true">{1}</a><div><p class="meta">{2}</p><h3><a href="{0}">{3}</a></h3><p>{4}</p>{5}</div></li>'.format(
                page_name(e.name), thumb, ' · '.join(meta), re.sub(r'</?a\b[^>]*>', '', e.title), e.counts(),
                '<p class="last"><b>%s</b> %s</p>' % (re.sub(r'</?a\b[^>]*>', '', last.title), last.clause()) if last else '')
        return '<ul class="index">%s</ul>' % out if out else '<p class="note">No experiments yet.</p>'

    def compute(self):
        rows, everything = '', [r for e in self.experiments for r in e.own]
        if not everything:
            return '<p class="note">No runs recorded yet.</p>'
        for name, link, runs in [(e.title, page_name(e.name), e.own) for e in self.experiments if e.own] + [('All experiments', None, everything)]:
            n = lambda *s: sum(r.status in s for r in runs) or ''
            rows += '<tr%s><td class="run">%s</td><td class="n" data-l="Runs">%s</td><td class="n" data-l="Finished">%s</td><td class="n" data-l="Failed">%s</td><td class="n" data-l="Interrupted">%s</td><td data-l="Compute">%s</td></tr>' % (
                '' if link else ' class="total"', '<a href="%s#record">%s</a>' % (link, name) if link else name, len(runs), n('finished'),
                n('failed'), n('interrupted'), ', '.join(filter(None, (
                    cost(runs), *('%d %s' % (n(s), s) for s in ('running', 'queued') if n(s))))) or 'none recorded')
        return ('<div class="scroll"><table class="runs"><thead><tr><th>Experiment</th><th class="n">Runs</th><th class="n">Finished</th><th class="n">Failed</th>'
                '<th class="n">Interrupted</th><th>Compute</th></tr></thead><tbody>%s</tbody></table></div>') % rows

    def html(self):
        g, toc, body = self.goal, [], ''

        def section(ident, title, content):
            nonlocal body
            if content.strip():
                toc.append('<li><a href="#%s">%s</a></li>' % (ident, title))
                body += '<section id="%s"><h2>%s</h2>\n%s</section>\n' % (ident, title, content)
        fold = lambda name, text: '<details><summary>%s</summary>%s</details>' % (name, g.html(text)) if text else ''
        steps, progress = self.roadmap(g.take('roadmap'))
        questions = [(e, q) for e in self.experiments for q in e.questions]
        n = sum(q.state == 'answered' for _, q in questions)
        progress = [progress] if progress else []
        progress += ['%d of %s answered' % (n, plural(len(questions), 'question'))] if questions else []
        section('objective', 'Objective', g.html(g.take('objective')) + fold('Scope', g.take('scope')) + fold('Changes', g.take('changes')))
        section('now', 'Now', g.html(g.take('now')) + ('<p class="note">%s</p>' % ' · '.join(progress) if progress else ''))
        section('review', 'Ready for your review', '<ol class="map">%s</ol>' % ''.join(
            '<li class="q-review"><a href="%s#%s"><span class="no"><i class="dot q-review"></i></span><span class="tx"><b>%s</b><span>%s</span></span><time>%s</time></a></li>' % (
                page_name(e.name), q.id, re.sub(r'</?a\b[^>]*>', '', q.title), q.clause(), q.date())
            for e, q in questions if q.state == 'review') if any(q.state == 'review' for _, q in questions) else '')
        linked = set(g.linked)                   # a link from a question does not put an experiment on the roadmap
        section('questions', 'Questions', g.html(g.take('questions')))
        g.linked = linked
        section('roadmap', 'Roadmap', steps + fold('Parked ideas', g.take('parked')))
        section('done', 'Done when', g.html(g.take('done when')))
        section('methods', 'Methods', self.method_tree())
        section('experiments-list', 'Experiments', self.index())
        section('compute', 'Compute', self.compute())
        runs = [r for e in self.experiments for r in e.own]
        return layout(self.title, '<p class="eyebrow">%s</p><h1>%s</h1>' % (span(runs) or 'Not started', esc(self.title)), toc, body, 'Overview')


def layout(title, head, toc, body, here):
    nav = ''.join('<a href="%s"%s>%s</a>' % (u, ' class="here"' if t == here else '', t) for t, u in (
        ('Overview', 'index.html'), ('Methods', 'index.html#methods'), ('Experiments', 'index.html#experiments-list')))
    katex = 'class="tex"' in head + body and os.path.isfile(os.path.join(TOOLS, 'katex', 'katex.min.js'))
    style = '<link rel="stylesheet" href="assets/katex/katex.min.css">\n' if katex else ''
    script = '<script src="assets/katex/katex.min.js"></script>' if katex else ''
    return '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
%s
<title>%s</title>
%s<link rel="stylesheet" href="assets/dashboard.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div><a class="brand" href="index.html">@@PROJECT@@</a><nav>%s</nav></div></header>
<div class="page%s">
<div class="head" id="main">%s</div>
<nav class="toc" aria-label="Contents"><ol>%s</ol></nav>
<main>
%s@@NOTES@@
<p class="foot">Built %s UTC from the project's own records. <a href="#main">Back to top</a></p>
</main>
</div>
%s<script src="assets/dashboard.js"></script>
</body>
</html>
''' % (MARK, esc(title), style, nav, ' overview' if here == 'Overview' else '', head, ''.join(toc), body, NOW.strftime('%Y-%m-%d %H:%M'), script)


def main():
    target = os.path.join(ROOT, 'dashboard')
    if os.path.isdir(target) and os.listdir(target):
        try:
            with open(os.path.join(target, 'index.html'), encoding='utf-8') as f:
                ours = MARK in f.read(2000)
        except OSError:
            ours = False
        if not ours:
            sys.exit('dashboard.py: dashboard/ holds something else; move it first')
    work = tempfile.mkdtemp(prefix='.dashboard-', dir=ROOT)
    try:
        os.chmod(work, 0o755)
        project = Project(work)
        pages = {page_name(e.name): e.html() for e in project.experiments}
        pages['index.html'] = project.html()
        notes = ''
        if warnings:
            notes = '<details class="problems"><summary>%s from building this page</summary><ul>%s</ul></details>' % (
                plural(len(warnings), 'note'), ''.join('<li>%s</li>' % esc(w) for w in warnings))
        for name, text in pages.items():
            text = text.replace('@@PROJECT@@', esc(project.title)).replace('@@NOTES@@', notes if name == 'index.html' else '')
            with open(os.path.join(work, name), 'w', encoding='utf-8') as f:
                f.write(text)
        assets = os.path.join(work, 'assets')
        os.makedirs(assets)
        for name in ('dashboard.css', 'dashboard.js', 'fonts/HankenGrotesk.woff2', 'fonts/OFL.txt'):
            if os.path.isfile(os.path.join(TOOLS, name)):
                shutil.copyfile(os.path.join(TOOLS, name), os.path.join(assets, os.path.basename(name)))
        if os.path.isdir(os.path.join(TOOLS, 'katex')):
            shutil.copytree(os.path.join(TOOLS, 'katex'), os.path.join(assets, 'katex'))
        shutil.rmtree(target, ignore_errors=True)
        os.rename(work, target)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print('Built dashboard/index.html and %s' % plural(len(project.experiments), 'experiment page'))


if __name__ == '__main__':
    main()
