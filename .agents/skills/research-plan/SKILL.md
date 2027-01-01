---
name: research-plan
description: Plan research direction and methods. Use when starting or resuming a research project, drafting the goal or roadmap, choosing what to do next, surveying prior work, or adding, refining or comparing methods. Not for designing one experiment, running it, or interpreting its results.
---

# Research plan

Records: `GOAL.md` for direction, `METHODS.md` for designs. **Keep the direction** in `AGENTS.md` says what needs approval. Planning installs nothing, runs nothing and is not permission to spend.

## Start a project

1. Draft **Objective** from the user's own words or existing material. Mark guesses as guesses, ask at most two questions at a time, and leave the rest unknown.
2. Suggest **Scope** and **Done when** as evidence that could turn out either way, not as activities. The researcher confirms them.
3. Draft a short roadmap, each step marked `(proposed)` until the researcher approves it, and suggest a budget and stopping condition for the first. Search prior work before approval when it could change the design, the baseline or a claim of novelty.

## Order the roadmap

- Each step names the uncertainty it removes and the cheapest test that would remove it.
- Put first the step whose failure would change the most. Reproducing the baseline usually comes before improving on it.
- A step that would not change a decision, a method or a claim does not belong.

## Develop methods

- Record every idea in `METHODS.md`, tested or not. State what it does, why it might work, its assumptions, and how it could fail.
- Small changes stay in their pilot. Give a reusable or formally tested variant its own entry, with its parent and the **one** change from it. If two things change, make two variants or say why they cannot be separated.
- Define symbols before using them. Check units, limits and a simple case by hand before suggesting code.
- After a test, link the evidence, say where it held and where it did not, and suggest `adopted`, `dropped` or a child with the next refinement, and the change to **Versions in use** in each experiment it affects. Keep dropped methods and the reason.
- To carry a method to another experiment, say what the last one established, what the new setting tests that it did not, and what must stay fixed for the two to be comparable.

## Decide what is next

1. Read **Now**, the roadmap, the project questions, and the answers they link to. If the project is stale, first list what is recorded, what is assumed, and what is missing.
2. Recommend one step: what it would settle, its rough cost, and what each outcome would change. Say which roadmap step it serves and how much of that step's budget is left. Mention an alternative only if it is close.
3. If the best next work fits no approved step, or would promote a **Parked** idea, propose it: the evidence for it and what it would displace. Then wait.

For prior work, related work or any claim of novelty, read [literature.md](references/literature.md).

Next: the `experiment` skill designs the chosen step.
