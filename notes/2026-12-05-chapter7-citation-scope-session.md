# Chapter 7 citation scope and the other-steps figure

December 5, 2026

## Resume here

Keep the current other-steps figure as agreed. The open decision is how to express its red arrow in the formal schema. The diagram uses “undermines” to show where citation-scope evidence weakens the case for step use. Decide whether the prose will treat that arrow as a schematic annotation or formalize the attack in ASPIC+. Keep the 70-card accrual rebuild paused while the Chapter 7 schema is being settled. [Current figure](../output/defeasible-reasoning-v4/scoped-to-other-steps.png) · [Prior handoff](2026-12-05-chapter6-v4-reasoning-session.md)

## Figures and manuscript

- Chapter 6 now defines `U(x)` in the local draft. Both `r_1` and `r_{2b}` include the source-unreliability premise. `r_{2a}(y,x)` runs from `Cite(y,x)` to `Use(y,x)`. [Chapter 6 draft](../dissertation/chapters/6-contribution-3.tex)
- The revised Boltzmann figure shows `CitationScopedTo(y,x,w)` defeasibly supporting `Use(y,w)`. `Use(y,w)` and `U(w)` are joint premises for `r_{2b}(y,w)` and its conclusion `UP(w,y)`. Protocol-level scope can be written `CitationScopedTo(y,x,x)`. A script mention supports use of the implementation when the context connects that script to the authors’ averaging. The local Chapter 7 Boltzmann paragraph and image reference were updated. [Boltzmann figure](../output/defeasible-reasoning-v4/boltzmann.png) · [Chapter 7 draft](../dissertation/chapters/7-contribution-4.tex)
- The other-steps figure shows `Cite(y,x)` feeding `Use(y,w)` through an arrow labeled `r_{2a}(y,x)`. A red double-line arrow labeled “undermines” runs from `¬CitationScopedTo(y,x,w)` to `Use(y,w)`. `Use(y,w)` and `U(w)` then feed `r_{2b}(y,w)` and `UP(w,y)`. The figure uses the negated scope claim as its only scope box. Its `r_{2a}` arrow leaves the link from protocol `x` to step `w` implicit and differs from the Chapter 6 rule’s conclusion. We agreed to keep this figure because `UP(w,y)` is the assessment target. [TikZ source](../scripts/diagram-sources/chapter-7-scoped-to-other-steps-v4.tex)
- Both PNGs are in `output/defeasible-reasoning-v4/` and copied to the local dissertation’s `img/reasoning-vis/`. The v4 generator selects the new sources. The dissertation directory is Git-ignored. The revised other-steps prose and figure embed were discussed in chat and still need to be reconciled with the local draft. [Figure generator](../scripts/generate_reasoning_diagrams.py)

## Scope of the attack

`ScopedTo(y,z) ⇒ ¬Use(y,z)` has the wrong direction for scope evidence. Evidence that a particular citation is limited to other steps can weaken the case for averaging use based on that occurrence. A separate citation can support averaging use. A publication-wide non-use conclusion requires evidence about what the authors did across the publication.

The last proposed notation was `b_1(y,x,w): ¬CitationScopedTo(y,x,w) ⇒ Undermines(Use(y,w), r_{2b}(y,w))`. This was a schematic reading of the figure and remains a proposal. In ASPIC+, undermining requires a contrary of an ordinary premise. The current figure derives `Use(y,w)` via `r_{2a}`, so the red arrow needs an explicit interpretation if the chapter gives it a formal ASPIC+ reading. A rebuttal of the derived use claim would require evidence for `¬Use(y,w)`. [Modgil and Prakken, ASPIC+ tutorial](https://journals.sagepub.com/doi/full/10.1080/19462166.2013.869766)

## December 6 resumption

The local Chapter 7 draft now embeds the agreed other-steps figure and reads its red arrow as a schematic annotation about evidence from a single citation occurrence. The text explains that formal ASPIC+ undermining targets an ordinary premise and that the figure's `r_{2a}` arrow compresses the step-use question. The formal `r_{2a}` still concludes protocol use. Both propagation rules include the applicable unreliability premise.

The earlier publication-wide non-use rule and its strict exception were removed from the prose. The Tzirakis and Alberti example now explains how one citation can support averaging use independently of separate scaling citations. The 70-card accrual rebuild remains paused. [Chapter 7 draft](../dissertation/chapters/7-contribution-4.tex)

The Chapter 7 background-citation figure now shows `BackgroundCitation(y,x)` by itself. The red connector marks the undercut of `r_{2a}(y,x)`, and the propagation inference includes `U(x)`. [Background citation figure](../output/defeasible-reasoning-v4/background-citation.png)
