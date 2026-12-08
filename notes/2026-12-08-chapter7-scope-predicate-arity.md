# Chapter 7: scope rule, predicate arity and argument order

December 8, 2026 (continues [the single-occurrence High draft](2026-12-07-chapter7-single-occurrence-high-draft.md))

## Resume here

Settle two decisions, then apply them across the v5 sources and the [High draft](../output/accrual-rule-drafts/high-one-occurrence.tex) and regenerate with `python3 scripts/generate_reasoning_diagrams.py --v5`:

1. **Argument order** of the four-place predicates (see below). Claude recommends `(y,x,c,w)`. The user has not confirmed it.
2. **Name of the scope → Use rule**: reuse `r_{2a}` at the occurrence level, or give it a new number? It is still labelled "supports".

The open questions from December 7 also remain: adopt single-occurrence `r_5` or keep the ⋀ rule, the Medium boundary, the Chapter 6 "undermines" labels, and the explanatory paragraph.

## Decided this session

- **Scope → Use is a defeasible rule.** It is `CitationScopedTo ⇒ Use(y,w)`, one named instance per occurrence. It has to be defeasible for three reasons: a scoped citation does not guarantee use; ASPIC+ rebuttal only attacks conclusions of defeasible rules (so `¬Use` can rebut `Use` and the priority `r_5 < r_use` has something to compare); and a name lets an undercutter target one occurrence. The figures already draw this arrow in the double-arrow `inference` style. Only the "supports" label is wrong. It appears in:
  - `scripts/diagram-sources/chapter-7-averaging-citation-scope-v5.tex:21`
  - `scripts/diagram-sources/chapter-7-protocol-level-v5.tex`
  - `scripts/diagram-sources/chapter-7-rules-of-accrual-v5.tex:65`
- **Add `x` (the cited WJH protocol) to both scope predicates.** `CitationScopedToOther` needs `x`. `CitationScopedTo` arguably does not, but the user wants the two predicates to be parallel.
- **`Cite(y,x)` was removed from the protocol-level figure.** The scope predicate already says that `y` cites `x`. The figure now has the same layout as the averaging-step figure: `CitationScopedTo(y,c,x)` supports `Use(y,x)`, then `∧ U(x)`, then `r_{2b}(y,x)`, then `UP(x,y)`. This also removed the `r_{2a}(y,x)` arrow from `Cite`. **This is the only change made to the sources this session.** [Rendered figure](../output/defeasible-reasoning-v5/protocol-level-citation.png)

## Argument order: the recommendation

The user proposed `(y,c,w,x)`. Claude recommended `CitationScopedTo(y,x,c,w)` and `CitationScopedToOther(y,x,c,w)`:

- It extends the chapter's existing `CitationScopedTo(y,x,w)`.
- The occurrence `c` belongs to *y citing x*, so it comes right after that pair. The occurrence set should then be written `C(y,x)` instead of `C(y)`.
- `w` comes last, after "ScopedTo", so the predicate reads "y's citation c of x is scoped to w".
- The protocol-level case becomes `CitationScopedTo(y,x,c,x)`, which matches the current `(y,x,x)`.
- Removing `Cite(y,x)` weakens one earlier reason for this order (matching `Cite(y,x)`'s arguments), but the other reasons still hold.
- `(y,c,w,x)` would need fewer edits, but it puts `x` after the scope target.

**Rule names should carry `x` too.** In ASPIC+ a scheme's name lists its free variables, so the names would be `r_5(y,x,c,w)` and `r_6(y,x,w)`. This is not yet confirmed.

## Not yet changed

- The four-place predicates have not been applied anywhere.
- The "supports" label has not been renamed.
- The "undermines" label on `¬Use → Use` in `chapter-7-rules-of-accrual-v5.tex` should become "rebuts" once `Use` is derived by a rule.
- The Medium panel of the rules-of-accrual figure deliberately keeps "`Cite(y,x)` with no hit". A citation with no hit has no scope fact.
- The v2–v4 sources and `dissertation/chapters/7-contribution-4.tex` are untouched.
