# [What this experiment measures]

<!--
FORMAT REFERENCE, not a real experiment. Copy this folder to experiments/<short-name>/ and replace the brackets.
Only the title is required to start. Delete sections and comments you do not need.
The title names what is measured, not the result.
-->

Serves: [roadmap item in GOAL.md]

## Setup

<!--
About five sentences: the baseline by its exact name and version; what changes, linked to METHODS.md;
the data or inputs, with version, licence and splits; the metric, its direction and unit; what counts as one independent sample.
A schematic can go here as an image: ![Setup](figures/setup.svg)
-->

[Baseline. What changes. Data or inputs. Metric and what is compared.]

### Versions in use

<!--
One row per method, baselines included: what its name means in this experiment today. Delete this until there is a version to choose.
Version: every choice that materially affects results, such as training strategy, checkpoint, deployment algorithm and key settings.
Link to the METHODS.md entry, pilot or configuration that records them; spell out only what no link covers.
Chosen on: the evidence that selected it, and whether that was validation, development or test data. A version that only looked best
on test results is a candidate, not in use, until data that played no part in choosing it confirms it.
Not used: only alternatives a reader might expect instead, such as a later, better-looking or no longer runnable one, with the reason.
Reviewed through: the last pilot checked for changes to this table, so that the next check starts there. Name other experiments if checked.
An agent marks a row it adds or changes (proposed) and keeps the confirmed version in the row until the researcher confirms the new one.
-->

| Method | Version in use | Chosen on | Not used, and why |
| --- | --- | --- | --- |
| [New method] | [training, checkpoint, deployment; links] | [pilot; validation, development or test] | [version: reason] |
| [Baseline] | [training, checkpoint, deployment; links] | [pilot or publication] | [version: reason] |

Reviewed through [last pilot checked]

## Questions

<!--
One ### heading per question, in the order they came up. New questions go at the end.

Status comes from the text under the heading:
  **Answer.**                      answered: one or two sentences
  **So far.**                      provisional: still being tested
  **So far (ready for review).**   evidence complete, waiting for the researcher
  none of these                    still being tested

A figure is an image followed by the list below. Write the list before running; the image appears once it is made.
`runs` matches the `label` in each run.json, and may use * or a comma-separated list. It matches every attempt with that label.
List exact labels to have planned runs that are not submitted yet shown as such.
For another experiment's runs, write <experiment>:<label>.
If a table or a number answers the question, leave the figure out and name the runs on a line of their own:
Runs: `p03-base-s1`, `p03-new-*`
-->

### [First question?]

Decide: [the result that would mean yes, no, or cannot tell]

Cost: [estimate and its basis; hard limit]

![What is plotted](figures/first-question.svg)
- x: [quantity and unit]
- y: [quantity and unit]
- series: [baseline, new method]
- runs: [label-*]
- caption: [what to look for, sample size, and what the error bars show]

<details>
<summary>Details</summary>

<!-- Use the lines that help. A caveat that changes the answer belongs in the answer. -->

**Observed.** [Effect, interval, n and the independent unit]

**Interpretation.** [What this supports, judged by Decide, and where it stops holding]

**Hypotheses, untested.** [What might explain it, and what would tell them apart]

**Runs.** [Planned, used, failed, retried, excluded, never started, with reasons]

</details>

### [A question the first result raised?]

Decide: [the result that would settle it]

## Pilots

<!--
What was tried and why it changed, oldest first. One ### heading per pilot, numbered P01, P02, ... with a plain title.
A pilot is one research decision. It may use many runs, saved results or none; a retry is a run, not a pilot.
Start run labels with its number and a dash, such as p02-new-s1. Coming back to earlier work is a new pilot: "Starting from [P03](#p03)".
Keep the finding to one or two sentences: what was compared, what happened, and what that rules in or out.
#p03 works on the dashboard even if the title changes.
What to do next goes under Now in GOAL.md, not here.
-->

### P01 · [What you did, in plain words]

[Why you tried it, in a sentence.]

**Found.** [What happened, compared with what, and what it changes.] Runs: `p01-*`

## Takeaways

<!-- What the questions show together: what holds, what conflicts, where it stops holding. Negative results included. -->

## Related work

<!-- The three to five closest works: a checked link, what each did, and how this differs. -->
