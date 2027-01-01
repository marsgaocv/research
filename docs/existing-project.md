# Add it to an existing project

Your code stays where it is, and old experiments need no conversion. Only new work has to follow the template.

## 1. Copy the files in

Commit your current work first. Clone the template beside your project. Then, from your project, on a new branch:

```bash
T=../research-template            # where you cloned it
git checkout -b research-template
mkdir -p experiments .claude/skills
cp -Rn "$T"/AGENTS.md "$T"/CLAUDE.md "$T"/GOAL.md "$T"/METHODS.md "$T"/tools "$T"/.agents .
cp -Rn "$T"/experiments/example experiments/
cp -Rn "$T"/.claude/skills/. .claude/skills/
git status --short
```

`-n` never overwrites a file you already have. Merge these by hand if they existed:

- **`AGENTS.md` or `CLAUDE.md`:** keep the rules that are still true, add the template's, and delete whatever conflicts or repeats. Two sets of rules will both be followed. `CLAUDE.md` needs the line `@AGENTS.md`.
- **`.gitignore`:** add `/dashboard/`, and the lines under "Large or private files inside runs" from the template.
- **A skill or tool with the same name:** compare the two with `diff`, and keep one.

Commit the result before your first recorded run, so that the run points to it.

An existing `experiments/` folder is fine. Any subfolder with a `README.md` gets a dashboard page.

## 2. Draft the records from what exists

> Read AGENTS.md. This project already has code and results. Draft GOAL.md and METHODS.md from [notes, paper draft, main scripts]. Mark guesses, and do not run or move anything.

Then retire the old records, so that each fact has one home. Stop updating old logs, status pages and indexes, and delete any rule that tells agents to update them. Keep the files, each with a first line that says where that information lives now.

Correct the objective and approve the roadmap. Fill in **Project facts** in `AGENTS.md`.

## 3. Bring in only the history you need

Make an experiment page only for results behind a current claim. Link to everything else where it is.

For each experiment still in use, fill in [Versions in use](../experiments/example/README.md#versions-in-use) before the next comparison. Ask the agent to search the whole history, not only recent work, and to say what data each version was chosen on. Confirm the rows yourself.

Keep the identifiers you already use. Campaign C36 stays C36: put it under **Pilots** as `### C36 · What was done`, and continue the same numbering. A new experiment starts at P01.

An old run needs one small file, `experiments/<name>/runs/<date>-<label>/run.json`:

```json
{"label": "base-s1", "status": "finished", "note": "Entered by hand from the 2024 logs."}
```

Leave unknown values out or `null`; the dashboard shows them as unknown. [More fields](../.agents/skills/experiment/references/long-runs.md#records-by-hand) are optional. Never write a deciding criterion as if it had been set before an old run.

## 4. Record new runs

Create a page for the new experiment, then put the wrapper in front of the command you already use:

```bash
cp -r experiments/example experiments/<name>
python tools/run.py <name> <label> --collect 'results/*.json' -- <your usual command>
```

`--collect` is optional and copies the result files that this run wrote. Inside a Slurm script, use the same line in front of `srun`.

All of this is new files on one branch, so dropping the branch undoes it.
