# Chapter 7 accrual rules and citation interactions

December 7, 2026

## Reviewed accrual rules

These rules reproduce the human assessments for all 31 patterns covering 70 publications. The review moved 14 publications from Medium to High. The original CSV subtotals are 6 High, 38 Medium, and 26 Negligible. [Reviewed CSV](../results/chpt7-accrual-keyword-to-visual-patterns.csv)

| Provisional risk | Keyword pattern | Publications |
|---|---|---:|
| High | At least one affected-step hit. | 20 |
| Medium | Zero affected-step hits and at least one protocol-level hit or default inference. | 24 |
| Negligible | At least one other-step hit and zero hits or inferences in all other categories. | 26 |

Multiple hits can come from one citation context. Each context with no keyword hits contributes one default inference. An affected-step hit flags a citation to check for actual use.

## Three-panel figure draft

![High, Medium, and Negligible citation interactions](../output/accrual-rule-drafts/accrual-interactions.png)

In the figure, c₁ and c₂ are citation occurrences, y is the citing publication, x is the WJH protocol, and w is the affected step or script.

- **High.** An affected-step citation supports Use(y,w). A separate citation to another step excludes w from its own scope. The blue bar shows the exception undercutting the inference from that local scope to publication-wide ¬Use(y,w). In v4, Use(y,w) and U(w) jointly support UP(w,y) through r₂ᵦ(y,w).
- **Medium.** An other-step citation can coexist with a default context or a protocol-level citation. The default context leaves its scope open. A protocol-level citation supports Use(y,x) and leaves Use(y,w) open. Either cue can yield Medium by itself when there is no affected-step hit.
- **Negligible.** The draft illustrates review confirming that all citation scopes exclude w. The notebook sketch places default plus other-step at Negligible. The reviewed CSV keeps that combination at Medium while the default context is unresolved. If review confirms that all contexts exclude w, the rating can drop to Negligible.

## Open ASPIC+ modeling decision

The current figure uses the **separate-occurrence undercut**, which targets the applicability of the inference to publication-wide non-use. The earlier interaction source labels that rule b₁, and the v4 other-step figure uses u₃. The current draft uses u₃ for the inference being undercut.

**Rule priority** is another way to model the conflict. A proposed ordering preferring the affected-step rule over u₃ could let the direct-use argument prevail under a last-link ordering when both defeasible arguments are built. The keyword-stage High rating is established for this pattern. The formal choice between the undercut and rule priority remains open. [Chapter 7 interaction source](../scripts/diagram-sources/chapter-7-interactions.tex) · [V4 other-step source](../scripts/diagram-sources/chapter-7-scoped-to-other-steps-v4.tex) · [Modgil and Prakken, ASPIC+ tutorial, §3.5](https://journals.sagepub.com/doi/full/10.1080/19462166.2013.869766)
