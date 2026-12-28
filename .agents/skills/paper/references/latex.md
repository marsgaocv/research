<!--
Adapted in part from the "paper-overleaf" skill by Wenhao Chai, github.com/wenhaochai/codex-plugins,
commit 9d5a4eb, MIT according to its README. Changes: nothing is pulled, pushed or edited without permission.
-->

# LaTeX and Overleaf

## Before touching files

- Find the main file (the one with `\documentclass`) and follow `\input` and `\include`.
- Check `git status`. If there are uncommitted changes or the copy may be behind, tell the author. Pull or sync only with permission.
- Read the sections on either side of the target, so that nothing is repeated or contradicted.

## When asked to edit

- Change only the requested text. Keep the author's macros, line breaks and spelling, so the diff stays small.
- If the author wants marked changes, wrap new text in `\textcolor{red}{...}`. Remove the mark once it is approved, and check that none remain before submission.
- Keep comments in the source short. The source becomes public on arXiv.
- Compile afterwards and look at the affected pages. If LaTeX is not installed, say that it was not compiled.
- Pushing to Overleaf publishes to every collaborator. Ask each time, unless the author has given standing permission.

## Citations

Search the existing `.bib` for the key first. If it is missing, open the paper, then propose an entry with the published version where there is one. `\citet` is part of the sentence and `\citep` is not. The guide's C section gives the entry format.

## Figures and numbers

- Copy figure PDFs from the experiment's `figures/` folder and keep the script that made them. Do not edit them in the paper folder.
- For each number, note where it comes from (experiment and question) in your reply, so that the author can check it.
- Use one command for cross-references throughout, such as `\cref` or `\autoref`.
