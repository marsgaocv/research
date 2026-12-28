<!--
Adapted from the "review" skill by Wenhao Chai, github.com/wenhaochai/codex-plugins, commit 9d5a4eb,
MIT according to its README. Changes: shortened, made independent of venue and field, no simulated verdict,
report goes in the reply unless a file is requested.
-->

# Review before submission

Review the author's own draft. Report only; change nothing. Do not guess about text you have not read.

## 1. Mechanical checks

Report each as pass, fail or not checked. Use tools that are installed, and build outside the source folder.

- It compiles, with no undefined references or citations (`latexmk`, then the `.log`).
- The page count and format meet the venue's current rules.
- No leftovers: `grep -rnE 'TODO|FIXME|TBD|XXX|\?\?|\\textcolor\{red\}' --include='*.tex' .`
- Every figure and table is referenced; every appendix that is mentioned exists.
- Each reference is real, has the right authors, title, year and venue, and appears once.
- Numbers agree across abstract, text, tables and captions, and with the run records.

If it does not compile, say so first. The PDF checks then remain undone.

## 2. Best interpretation

In four to ten sentences, state the problem, idea, evidence and contribution as a sympathetic expert would. Drop any later criticism that this summary already answers.

## 3. Questions for each part

- **Abstract and introduction:** which result supports each claim? Does the paper deliver what it promises? Is a favourable subset presented as the whole? Is prior work described fairly?
- **Method:** where did you have to fill something in? Are all symbols defined? Were alternatives considered? For each theorem, find the key step and check it.
- **Experiments:** is the strongest baseline there, equally tuned? What are n and the independent unit? Is each gain larger than the variation? Which missing experiment would most threaten the main claim?
- **Limitations:** what is the worst failure the paper does not mention?
- **Figures and tables:** do they stand alone, carry one message each, and stay readable in print?
- **Writing:** use the writing guide and cite its rule numbers.

## 4. Write each weakness so it can be acted on

> **Where:** section and quoted text. **Problem:** what is wrong. **Why it matters:** the claim it threatens. **Fix:** the specific experiment, citation or rewrite. **Severity:** must fix, should fix, or minor.

| Too vague | Specific |
| --- | --- |
| Missing references | Missing [paper], which already shows [result] |
| X is unclear | The description of X omits Y |
| Not novel | [Paper] uses the same mechanism; the difference is only Z |
| Needs more experiments | Without [test], [claim] could also be explained by [rival] |

## 5. Filter

Drop or rewrite a point that has no location, is only a preference, invents a venue rule, or amounts to "not the best score", "not enough compute" or "not novel" without a specific reason. Do not pad the list. Write about the paper, not its authors.

## 6. Report

1. Two or three sentences: the state of the paper and what matters most.
2. Mechanical checks.
3. Best interpretation and real strengths.
4. Weaknesses, must-fix first.
5. The three changes that would most strengthen the paper.
6. Open choices for the author (names, structure, framing), without choosing.

Do not predict acceptance.
