---
name: paper
description: Write, revise and review research manuscripts. Use for any work on a paper, abstract, rebuttal or its LaTeX, including outlining, polishing, checking claims and citations, and review before submission. Not for experiment pages, documentation, or peer review of other people's papers.
license: See the notices in references/ for adapted material (CC BY 4.0, MIT).
---

# Paper

## How to work

- **Suggest by default.** Quote the text, name the weakness, and give the exact rewrite. Edit files only when asked, and then only what was asked.
- **Never** pull, push or sync a paper without permission, or commit it to another remote.
- **The author decides** names, title, structure, framing, and the removal of whole paragraphs. Offer two or three options.
- Follow the venue's rules first, including its policy on AI use, then the paper's existing style, then the guides here.

## Prepare the paper

Read the project's questions, answers and pilots, then propose:

- **Story:** the scientific question, the gap, the idea, what was found and why it matters, with one to three main contributions.
- **Outline and main figures:** what each section argues and the one message of each figure.
- **Useful earlier work:** pilots and exploratory runs that can serve as ablations, diagnostics or supplementary results. Reuse a comparison only if it is fair and its runs are valid. Say in the paper when an analysis was chosen after seeing results, and report related results that disagree.
- **Missing evidence:** what each claim still lacks, those that threaten the main claim first. Listing it is not permission to run it.

## Start from the claims

1. List the main claims in one sentence each. For each, link the answered question and the figure or table that shows it. Keep this map in your reply, not in the manuscript or its source comments.
2. Match the strength of the wording to the evidence:

   | Wording | Needs |
   | --- | --- |
   | "is better" | A fair comparison with uncertainty |
   | "because of X" | An experiment that isolates X |
   | "generalizes" | Tests outside the setting it was developed in |
   | "is equivalent" | An interval inside a margin set in advance |

3. An answer marked **So far** cannot support a claim until the researcher approves it.
4. Copy numbers from run records or tables, never from memory. Put `??` where one is missing and say what would fill it. The same number must agree across text, tables, captions and abstract.
5. Never invent a citation. Open each paper you cite, and propose the bibliography entry instead of adding it silently.

Organize the prose by question, method and finding, not by the order the work was done. Leave out pilot numbers, run labels, commit hashes, file names and implementation history; keep the details a reader needs to reproduce the result.

A caveat that changes a claim stays beside the claim. Other limitations go in their own section.

## Which reference to read

| Task | Read |
| --- | --- |
| Outline or draft | [writing-guide.md](references/writing-guide.md): G, S and L sections; then [style.md](references/style.md) |
| Revise a section | [style.md](references/style.md), and the guide's L and F sections |
| Citations | The guide's C section |
| Review before submission | [review.md](references/review.md) |
| LaTeX, Overleaf, marked changes | [latex.md](references/latex.md) |
| Appendix, final layout, submission, release | The guide's AP, LA, SUB, CR and D sections |
| Figures, tables and captions | The `figure` skill |

Search the guide for its section headings, such as `## **Citations**`, and read only those parts.

## Before replying

Reread each suggested sentence. Does it say compared with what, and by how much? Would removing a word lose anything? Does it claim more than the source shows?
