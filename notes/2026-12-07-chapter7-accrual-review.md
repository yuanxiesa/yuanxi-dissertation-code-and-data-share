# Chapter 7 accrual review

December 7, 2026

## Resume here

Continue the medium-tier review in the [editable CSV](../results/chpt7-accrual-keyword-to-visual-patterns.csv). The last pattern discussed had two other-step hits, one affected-step hit, one protocol-level hit, and zero default inferences. We agreed that its affected-step hit warrants provisional high risk. The next row has three other-step hits and one default inference. The original 31-pattern table covers 70 publications, with 6 high, 38 medium, and 26 negligible under version 1. Those are the starting totals before the human review.

## Decisions from the review

- **Negligible risk** replaces “not at risk” to reflect the limited precision of keyword screening. The existing high and negligible tiers were accepted as starting points. When every context has only other-step hits, the provisional tier is negligible. If a no-hit context remains alongside those hits, use of the affected component remains open and the provisional tier is medium.
- **One affected-step hit is sufficient for provisional high risk.** The hit flags direct support for `Use(y,w)`, where `w` is the affected step or script. Other-step hits and default inferences do not lower that provisional tier by their counts. In human review, verify that the citation actually attributes use of `w` to the cited method. If the hit merely mentions `w`, reassess from the remaining contexts.
- **Other-step scope applies to the citation occurrence.** If one citation supports use of `w` and separate citations concern only other operations, those scopes leave the direct use argument intact. Multiple other-step hits can come from one context and do not by themselves establish publication-wide non-use.
- **Protocol-level cues alone give medium risk.** Protocol use `Use(y,x)` gives an indirect, defeasible reason to infer affected-step use `Use(y,w)`. The current chapter and v4 figures contain no explicit `r_4`. `Use(y,x)` is compatible with `¬Use(y,w)` because authors may omit or replace the component. A warranted non-use argument challenges the inferred `Use(y,w)` while leaving protocol use intact. Repeated protocol-level hits may reinforce the protocol-use premise and leave the provisional tier at medium.
- **Default inferences leave scope open.** Each context with no hit contributes one default inference. More such contexts give more opportunities for review without adding direct evidence of use or non-use. One of them can independently support affected-step use if its scope is confirmed.

## Formal basis

In v4, `Use(y,w)` and `U(w)` jointly support the defeasible inference to `UP(w,y)` via `r_{2b}(y,w)`. The other-step figure derives `¬Use(y,w)` via `u_3` and shows it undermining the use premise. The current keyword table limits the defeater to the citation occurrence, while the displayed rule leaves that limit implicit. The paragraph also writes `UP(y,w)` where the figure uses `UP(w,y)`. Keep these points in view when drafting the formal accrual rules. [Current Chapter 7](../dissertation/chapters/7-contribution-4.tex) · [V4 affected-step figure](../output/defeasible-reasoning-v4/boltzmann.png) · [V4 other-steps figure](../output/defeasible-reasoning-v4/scoped-to-other-steps.png)

In Prakken’s framework, rebuttal targets a defeasible conclusion, undermining targets an ordinary premise, and undercutting targets a defeasible inference. The number of keyword hits does not determine which argument defeats another. [Prakken (2010), §3.3](https://webspace.science.uu.nl/~prakk101/pubs/aspicAF.pdf)

## Model and software

- **Model:** GPT-6.2 Sol (`gpt-6.2-sol`), confirmed in the current session metadata.
- **Codex:** Codex CLI **0.174.0**, confirmed in the session metadata and by `codex --version`.

Finish the remaining human review before the independent AI analysis and comparison described in [the previous handoff](2026-12-07-chapter7-accrual-session.md).
