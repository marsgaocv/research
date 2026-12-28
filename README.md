# research

A lightweight template for research with AI agents, in any computational field. You write down the direction and the evidence; there are no forms, services or packages to set up.

## Start a project

1. Select **Use this template** on GitHub and clone your new repository.
2. Tell your agent your idea in a few sentences:

   > Read AGENTS.md. My idea: [a few sentences]. Draft the goal and suggest a first step.

3. Check the objective in [GOAL.md](GOAL.md). Everything else can wait.

Without an agent, write those sentences under **Objective** yourself.

## Add it to an existing project

1. On a branch, copy in `AGENTS.md`, `CLAUDE.md`, `GOAL.md`, `METHODS.md`, `experiments/example/`, `tools/`, `.agents/` and `.claude/skills/`. Merge files and ignore rules you already have. Your code stays where it is.
2. Ask your agent to draft the goal and methods from your notes, papers and code, with guesses marked. Correct the objective and approve the roadmap.
3. Make experiment pages only for work that supports current claims, and link to the rest. [Old runs](.agents/skills/experiment/references/long-runs.md#records-by-hand) need a label and a status; leave unknown values empty. Never write a deciding criterion as if it had been set in advance.
4. Put the wrapper in front of new runs.

## Three records

| Record | Answers |
| --- | --- |
| [GOAL.md](GOAL.md) | Where are we going, and what is next? |
| [METHODS.md](METHODS.md) | What designs exist, how did they evolve, and what is untested? |
| `experiments/<name>/README.md` | What did we ask, and what did we find? ([format](experiments/example/README.md)) |

Each experiment also holds its `figures/` and `runs/`. Put code wherever suits your project.

## Record a run

Put the wrapper in front of any command. It needs only Python 3.6 or later, on Linux or macOS.

```bash
python tools/run.py <experiment> <label> -- <command>
```

It saves the command, code version, settings, hardware, times, output and exit status in the experiment's `runs/` folder, whether the run succeeds or fails. `--help` covers result files and Slurm.

## See the dashboard

```bash
pip install -r tools/requirements.txt    # one small package, once; Python 3.7+
python tools/dashboard.py                # then open dashboard/index.html
```

It turns the three records and the runs into linked pages: an overview, and one page per experiment. There is nothing to fill in for it. Rebuild after a change; the pages are not in Git. They leave out commands, logs, notes and configuration, but read them before sharing, since your own text and figures are shown.

**Goal → method → question and planned figure → run → audit → answer → next step.**

Agents may write provisional answers. You decide the objective and review the main claims.

## Other files

[AGENTS.md](AGENTS.md) holds the agent rules, and `CLAUDE.md` only imports it.

## Skills

Agents load these when the work calls for them. You can also ask for one by name.

| Skill | Use |
| --- | --- |
| [research-plan](.agents/skills/research-plan/SKILL.md) | Draft the goal, order the roadmap, develop methods, check prior work |
| [experiment](.agents/skills/experiment/SKILL.md) | Design a question and its figure, check the pipeline, run |
| [audit](.agents/skills/audit/SKILL.md) | Check a result, then work out what it means |
| [figure](.agents/skills/figure/SKILL.md) | Make plots, diagrams and tables for the dashboard or a paper |
| [paper](.agents/skills/paper/SKILL.md) | Suggest edits, check claims, review before submission |

The files are in `.agents/skills/`, where Codex looks. `.claude/skills/` holds links to them for Claude Code. On Windows, turn on symbolic links in Git before cloning.

## Credits

The idea of organizing LLM-assisted research around bounded questions with a budget came from a talk by [Michael Y. Li](https://michaelyli.github.io/) on research campaigns. The question-first experiment page follows [Wenhao Chai's experiment template](https://wenhaochai.com/exps/pretrain-practice-template.html). Conversational setup was inspired by the [OpenRSI proposal-agent](https://github.com/OpenRSI-Foundation/OpenRSI-Index/blob/main/.agents/skills/proposal-agent/SKILL.md).

The dashboard's look follows his pages, with separately written code. It uses the [Hanken Grotesk](tools/fonts/OFL.txt) font (SIL Open Font License) and [KaTeX](tools/katex/LICENSE) 0.16.11 for formulas (MIT).

The figure and paper skills include the full text of the [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide) and [Writing Guide](https://github.com/zlab-princeton-internal/writing-guide) by Zhuang Liu, Zhuang Liu Lab @ Princeton University ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). They also adapt parts of Wenhao Chai's [writing skills and plot templates](https://github.com/wenhaochai/codex-plugins) (MIT, according to its README). Each file states its source version and changes.

[MIT license](LICENSE). Added tools, data and models keep their own licenses.
