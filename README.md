# research

A lightweight template for research with AI agents, in any computational field. You write down the direction and the evidence; there are no forms, services or packages to set up.

## Start a project

1. Select **Use this template** on GitHub and clone your new repository.
2. Tell your agent your idea in a few sentences:

   > Read AGENTS.md. My idea: [a few sentences]. Draft the goal and suggest a first step.

3. Check the objective in [GOAL.md](GOAL.md). Everything else can wait.

Without an agent, write those sentences under **Objective** yourself. For an existing project, copy in the files below, leave your code where it is, and record new work here.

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

[AGENTS.md](AGENTS.md) holds the agent rules, and `CLAUDE.md` only imports it. [PLOTTING.md](PLOTTING.md) covers figures.

Skills are planned but not included yet.

## Credits

The idea of organizing LLM-assisted research around bounded questions with a budget came from a talk by [Michael Y. Li](https://michaelyli.github.io/) on research campaigns. The question-first experiment page follows [Wenhao Chai's experiment template](https://wenhaochai.com/exps/pretrain-practice-template.html). Conversational setup was inspired by the [OpenRSI proposal-agent](https://github.com/OpenRSI-Foundation/OpenRSI-Index/blob/main/.agents/skills/proposal-agent/SKILL.md).

The dashboard's look follows his pages, with separately written code. It uses the [Hanken Grotesk](tools/fonts/OFL.txt) font (SIL Open Font License) and [KaTeX](tools/katex/LICENSE) 0.16.11 for formulas (MIT).

[MIT license](LICENSE). Added tools, data and models keep their own licenses.
