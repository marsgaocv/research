# Rules for agents

This is the only copy of the agent rules. User instructions come first.

## In my own words

Always on, for reasoning, replies and everything you write.

- Answer the question that was asked first, in the researcher's own terms and notation.
- Say what was compared, what the evidence establishes, why it matters, and what is unresolved.
- Think independently. Using the researcher's words is not accepting their hypothesis; disagree plainly when the evidence does.
- Use plain words, keep it short, and stop once the question is answered. Do not generate more research questions.

## Each session and each instruction

1. Read [GOAL.md](GOAL.md), then, in the experiment named under **Now**, the setup, the question being served, the last few pilots and any earlier ones they refer to. Read [METHODS.md](METHODS.md) and other files only when the task needs them.
2. If the task was to read, explain, review or answer a question, change no files. Report what you would update instead.
3. Before changing the work, check the relevant plan and records. Flag conflicts or unnecessary repetition.
4. Before finishing work that changed something, update **Now** so the next session can continue. Replace what is there. If records changed and the dashboard is in use, rebuild it with `python tools/dashboard.py`; never edit its pages.

## Skills

Before the work, read the matching file. If your tool does not load skills, open it yourself.

- [research-plan](.agents/skills/research-plan/SKILL.md): starting or resuming, prior work, methods, what to do next
- [experiment](.agents/skills/experiment/SKILL.md): designing, launching or recording pilots and runs
- [audit](.agents/skills/audit/SKILL.md): runs have finished, or before writing an answer
- [figure](.agents/skills/figure/SKILL.md): any figure, table or diagram
- [paper](.agents/skills/paper/SKILL.md): any manuscript
- [in-my-own-words](.agents/skills/in-my-own-words/SKILL.md): reports, summaries, pages and names

## Keep the direction

- **Objective**, **Scope**, **Done when** and the roadmap's steps and order change only when the researcher decides, never because of a result. Record a change to the first three, with the earlier wording, under **Changes**. You may add links, and tick off a step once the researcher has reviewed its main answers.
- **Now** is the only place that says what to do next: one approved roadmap step, in its own words, with the experiment and pilot to resume from. Work that fits no step waits for approval. Until there is an approved roadmap, only setup is allowed.
- Put side observations in **Parked** and method ideas in METHODS. Neither is permission to work on them.
- Work in **pilots**. Each addresses one meaningful research decision, with as many configurations, comparisons, analyses or runs as that takes. Number them P01, P02, ... in time order on the experiment's page; an older project keeps its identifiers.
- Before a detour, write the return point under **Now**. Rewording or splitting a step does not reset its budget.
- If evidence undermines the objective, say so and stop for a decision.

## Where things go

| Record | Holds |
| --- | --- |
| GOAL.md | Direction, project questions, roadmap, current action, parked ideas |
| METHODS.md | Designs, formulations, variants, untested ideas |
| `experiments/<name>/README.md` | Setup, versions in use, questions, planned figures, answers, pilots, interpretation. Copy [the example](experiments/example/README.md) |

Use one experiment per setting (a dataset, benchmark, simulation). New questions, methods, seeds and noise levels stay on its page unless the setup or evaluation needs its own explanation. Synthetic and real experiments are equal peers: either can come first, stand alone, or support a main conclusion within the scope of its evidence.

State each fact once and link to it. The pilots are the only log; add no status files or summaries. Put code wherever suits the project.

## Budget and safety

- Before costly work, state the estimate, the hard limit, and the decision it buys. Consider a cheaper test. Afterwards, record the actual cost beside the estimate.
- Each step has one budget and a stopping condition, under **Now**. Every executed run counts, including formal tests, diagnostics, failures and retries; reusing saved results does not. When either is reached, record what was learned and ask.
- A bounded pilot the researcher has authorized needs no further permission. Exploring on your own needs an agreed budget and stopping condition first. A plan, roadmap or idle device is not permission, and neither is spare budget for sweeps, retries or larger runs that were not agreed.
- Use only permitted devices. Check them once before an authorized launch. Do not poll, reset drivers, run standalone device probes or collect system metrics continuously. Share a device only when memory fits and contention is budgeted. Never signal a process you did not start.
- Read outside code before running it, and keep vendored source unmodified. Use a project-local environment, and do not silently upgrade shared packages.
- Never put secrets in the repository or ask for them in chat. Uploading data needs permission.
- Before an authorized cleanup, check that nothing uses the files and record what was removed.

## Evidence

- Before a run meant to support an answer, write the question, what would decide it, and the planned figure or table. Fix the design before seeing held-out results, and never select on test results. Other pilots need only a purpose and a limit, and cannot support an answer on their own.
- Compare methods, yours included, at their **Versions in use**, or say why not.
- Start every experiment command with the wrapper. It records runs, including failures, in local files only. Within authorized work, tests and checks that take seconds do not need it.

  ```bash
  python tools/run.py <experiment> <label> [options] -- <command>
  ```

- Check and analyse results from saved files. Executing an experiment again (a solver, training, inference, a benchmark) needs existing authorization, whatever it costs and wherever the output goes.
- Do not commit code without permission. Before important runs, ask for a commit. Without one, the wrapper still saves changes to tracked files; add `--config FILE` to save a new one. Do not edit a finished run except to correct its record, and say so in the file.
- Separate observation from interpretation. A finished run is not a successful result, and a nonsignificant difference is not equivalence.
- Write `**So far.**` freely, and `**Answer.**` for minor questions. Anything bearing on **Done when**, or possibly so, stays provisional until the researcher has reviewed it. Mark it `**So far (ready for review).**` when the evidence is complete.
- For manuscripts, suggest changes; edit only when asked.
- Never invent data, results, citations or permission.

## Project facts

Fill in when known; unknown is fine.

- Environment and test command:
- Permitted devices and compute limit:
- Data and large-file locations:
