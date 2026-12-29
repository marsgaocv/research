# Research template

A lightweight template for doing research with AI agents such as Claude Code and Codex, in any computational field. It keeps three things from getting lost: where the research is going, what each run was meant to show, and what the evidence supports.

Everything is Markdown and local files. There is no service, database or account.

![Overview page of the dashboard](docs/images/overview.png)

*The dashboard, generated from the project's own records. All screenshots show a synthetic demo: random test problems and small real computations, not research results.*

## Quick start

You need Git, Python 3.7 or later, and Linux or macOS.

1. **Create your project.** Select **Use this template** on GitHub, then clone your new repository.
2. **Tell your agent the idea**, in a few sentences:

   > Read AGENTS.md. My idea: [a few sentences]. Draft the goal and suggest a first step.

3. **Check the draft in [GOAL.md](GOAL.md).** Correct the objective and approve the first steps. Nothing runs before that.

Then follow the guide that fits:

- [Start a new project](docs/new-project.md)
- [Add it to an existing project](docs/existing-project.md), leaving code and old experiments as they are

To see the tools work first, run this from the repository:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r tools/requirements.txt                              # one small package, for the dashboard
cp -r experiments/example experiments/trial
python tools/run.py trial hello -- python -c "print('it works')"   # records the run
python tools/dashboard.py                                          # builds dashboard/index.html
```

Open `dashboard/index.html` in a browser. Afterwards, delete `experiments/trial/`.

## How research flows

**Goal → experiment → pilots, one decision at a time → question and planned figure → audit → answer → next step**

Pick an experiment, then work through it in **pilots**: check the data, change the method, find out why something failed, test a claim. Each is a few sentences on the experiment's page, in order. Then you can say: *"Run the next pilot, keep everything else fixed, and stop for analysis."*

| Record | Answers |
| --- | --- |
| [GOAL.md](GOAL.md) | Where are we going, what do we do next, and what do the experiments say together? |
| [METHODS.md](METHODS.md) | What designs exist, how did they evolve, and what is untested? |
| `experiments/<name>/README.md` | What did we ask, what did we try, and what did we find? ([format](experiments/example/README.md)) |

- **You** set the objective, approve the roadmap and review the main claims.
- **Agents** draft, run and check. They write provisional answers, park side ideas, and ask before spending beyond the step's budget, which every run counts towards.
- **Synthetic and real experiments are equal peers.** Either can come first or stand alone.
- **Each question is written before its runs**, with the result that would decide it. Every run saves a copy of that plan, so a later change shows.

These are instructions that agents follow, not locks. Review what matters.

## Six skills

Agents load a skill when the work calls for it. You can also ask for one by name.

| Skill | What it does |
| --- | --- |
| [research-plan](.agents/skills/research-plan/SKILL.md) | Drafts the goal, orders the roadmap, develops methods, checks prior work |
| [experiment](.agents/skills/experiment/SKILL.md) | Designs a question and its figure, checks the pipeline, launches runs |
| [audit](.agents/skills/audit/SKILL.md) | Checks a result from saved files, then works out what it means |
| [figure](.agents/skills/figure/SKILL.md) | Makes plots, diagrams and tables for the dashboard or a paper |
| [paper](.agents/skills/paper/SKILL.md) | Suggests edits, checks claims, reviews before submission |
| [in-my-own-words](.agents/skills/in-my-own-words/SKILL.md) | Keeps replies, reports and names short, plain and in your terms |

## Recording runs

Put the wrapper in front of any command. Your code needs no changes.

```bash
python tools/run.py <experiment> <label> -- <command>
```

It saves the command, code version, settings, hardware, times, output and exit status in `experiments/<experiment>/runs/`, whether the run succeeds or fails. `--help` covers result files, retries and Slurm.

## The dashboard

`python tools/dashboard.py` turns the records and runs into linked pages. There is nothing extra to fill in. Run it again after a change.

| A question, its answer and its figure | A figure planned before its runs |
| --- | --- |
| ![A question with its answer, criterion and figure](docs/images/question.png) | ![Empty axes for a planned figure](docs/images/planned.png) |

The pages leave out commands, logs, notes and configuration. Your own text and figures are shown, so read the pages before sharing them.

## What is where

```text
AGENTS.md        rules for agents; CLAUDE.md imports it
GOAL.md          direction
METHODS.md       designs
experiments/     one folder per setting: README.md, figures/, runs/
tools/           run.py, dashboard.py and their tests
.agents/skills/  the six skills; .claude/skills/ links to them
docs/            the two guides
```

**Known limits.** Slurm support has been tested only against a stand-in, not a real cluster. The dashboard has been checked in Chrome. Windows is not supported by the run wrapper, and the skill links need symbolic links turned on in Git.

## Credits

- **Workflow:** bounded questions with a budget come from a talk by [Michael Y. Li](https://michaelyli.github.io/). The question-first page and the dashboard's look follow [Wenhao Chai's experiment template](https://wenhaochai.com/exps/pretrain-practice-template.html), with separately written code. Conversational setup was inspired by the [OpenRSI proposal-agent](https://github.com/OpenRSI-Foundation/OpenRSI-Index/blob/main/.agents/skills/proposal-agent/SKILL.md).
- **Included guides:** the [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide) and [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide) by Zhuang Liu, Zhuang Liu Lab @ Princeton University ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
- **Adapted:** parts of Wenhao Chai's [writing skills and plot templates](https://github.com/wenhaochai/codex-plugins) (MIT, according to its README). Each file states its source version and changes.
- **Bundled:** [Hanken Grotesk](tools/fonts/OFL.txt) (SIL Open Font License) and [KaTeX](tools/katex/LICENSE) 0.16.11 (MIT).

[MIT license](LICENSE), except for the material above, which keeps its own.
