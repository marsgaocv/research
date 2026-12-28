<!--
Adapted from the "style" and "paper-overleaf" skills by Wenhao Chai, github.com/wenhaochai/codex-plugins,
commit 9d5a4eb, MIT according to its README. Changes: selected, reworded and made independent of the field.
-->

# Style: what to add to the writing guide

The Princeton guide comes first. This page adds habits it does not cover, and examples. Break any rule that makes a sentence awkward.

## Argument

- The reader is a busy peer. Make the first sentence of a section or paragraph the claim, not the setup. End on what follows from it.
- Cut whatever can go without weakening the argument: first sections, then paragraphs, then sentences.
- Be specific: named methods, real numbers, real failure cases.
- Start from the simplest example that contains the difficulty, then generalize.
- Say what the method does not do and what would defeat it.
- State an assumption or weakness once, plainly, without apology.

## Sections

- **Abstract:** the problem, the mechanism, the setup, the main result with a number, and what it means. If the first sentence would fit another paper, rewrite it.
- **Introduction:** the problem, the specific gap, why named prior approaches fall short, then this paper's idea and main result.
- **Method:** notation first, restrictive assumptions stated, only the derivations that the result needs.
- **Experiments:** each states what it tests, then the setup, the result, and the ablation that isolates the cause. Keep negative results.
- **Related work:** group by idea. Say how each group differs from this work, and be fair to it.
- **Conclusion:** what was shown, the most concrete remaining limit, and what follows. Do not repeat the abstract.

## Mathematics

- Define every symbol, index, function and operator where it first appears, with its type or shape when that matters.
- When a symbol returns after a gap, repeat its role: "if the rank $d$ is small".
- Punctuate a displayed equation as part of its sentence.
- State main theorems so that a reader can use them without the proof. Do not give a problem and an algorithm the same name.

## Rewrites

| Instead of | Write |
| --- | --- |
| We propose a novel framework for efficient simulation. | Each step costs $O(n^2)$; we replace the full sum with a tree and reduce it to $O(n \log n)$. |
| Extensive experiments demonstrate the effectiveness of our method. | On [three named benchmarks], it matches the strongest baseline at ?? times the cost. |
| Our method achieves state-of-the-art performance. | It exceeds the best previous result by ?? points on [benchmark]. |
| It may potentially help in certain scenarios. | It helps when the input is sparse (Table 3); on dense input it ties the baseline. |
| It is worth noting that recent advances have led to progress. | Delete it. |
| In this section, we discuss our methodology. | Delete it, and open with the section's claim. |
| Future work will explore other domains. | Delete it, or name the limit: "The method needs labelled validation data." |

Watch for: "leverage", "utilize", "facilitate", "to the best of our knowledge", "comprehensive", stacked hedges ("might possibly help in some cases"), "respectively" and long ", which" chains that make the reader match items up.
