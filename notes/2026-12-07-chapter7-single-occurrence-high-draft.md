# Chapter 7: single-occurrence defeasibility and the High-risk draft

December 7, 2026 (continues [the v5 session](2026-12-07-chapter7-accrual-v5-session.md))

## Resume here

Review the [High-risk draft](../output/accrual-rule-drafts/high-one-occurrence.png) ([TikZ source](../output/accrual-rule-drafts/high-one-occurrence.tex)). Then settle the open questions below before drawing Medium and Negligible or touching the v5 pipeline. Nothing in `scripts/` or `output/defeasible-reasoning-v5/` was changed for this. The chapter TeX was not updated either.

## The objection to v5

In v5, `r_6(y,w): ⋀_{c ∈ C(y)} ¬CitationScopedTo(y,c,w) ⇒ ¬Use(y,w)` fires only after every occurrence has been excluded. The user objected that this "shrinks the space of defeasibility". One `CitationScopedToOther(y,c,w)` should already be a defeasible reason for `¬Use(y,w)`. Conflict with an affected-step citation should then be settled by argument evaluation, not by a stronger rule premise. In effect, the conjunction writes accrual into the rule.

## The alternative drawn in the draft

- `r_5(y,c,w): CitationScopedToOther(y,c,w) ⇒ ¬Use(y,w)`, one instance per occurrence. The intermediate `¬CitationScopedTo(y,c,w)` node and `r_6` are dropped.
- `r_use(y,c,w): CitationScopedTo(y,c,w) ⇒ Use(y,w)`. **`r_use` is a placeholder name.** Use the chapter's existing name if one exists, for example an occurrence-level counterpart of `r_{2a}`.
- `Use(y,w)` and `¬Use(y,w)` **rebut** each other, in the ASPIC+ sense. It is not undermining, because `Use(y,w)` is the conclusion of a defeasible rule and not an ordinary premise.
- **Rule priority `r_5 < r_use`.** Only the rebuttal by the `r_use` argument succeeds as a defeat. Each argument has one defeasible rule at the point of conflict, so last link and weakest link agree (Prakken 2010, Example 6.20).
- **The draft shows:** one green `CitationScopedTo(y,c_1,w)` box ("one occurrence") against a red stack of `CitationScopedToOther(y,c,w)` boxes ("c_2,…,c_n, any number"). `¬Use(y,w)` is greyed out as defeated, and `Use(y,w)` and `UP(w,y)` are justified.

## Support from ASPIC+ (resources/)

- **Modgil & Prakken (2014) and Prakken (2010)** define three attack types: rebut (attacks a conclusion of a defeasible rule), undercut (attacks the rule's name; succeeds regardless of preference) and undermine (attacks an ordinary premise).
- **Preferences are compared at the point of conflict** (Def 3.12 in the tutorial). An attack on `UP(w,y)` therefore lands indirectly, on its subargument for `Use(y,w)`.
- **There is no accrual.** Each `r_5` instance is a separate argument, and the arguments' strengths do not add up. This is the formal basis for "one occurrence is enough for High".
- **Rule schemes have a name per instance** (tutorial §4.3), which matches occurrence indexing. An undercutter could target one occurrence's `r_5` instance.
- **Epistemic reasoning:** the tutorial (§3.5) associates it with weakest link. Note that if the scope facts are ordinary premises with their own ordering, weakest link also compares those premises.

## Open questions

1. **Adopt single-occurrence `r_5` with priority, or keep the v5 ⋀ rule?** The user rejected a pipeline-wide v6 for now and asked only for the High-risk draft.
2. **Medium boundary.** Under single-occurrence `r_5`, one other-step occurrence plus one occurrence with no hit gives Negligible, not Medium, because nothing rebuts `¬Use`. Decide whether that is acceptable. The alternative is to treat a silent occurrence as an undercutter of `r_5`, which seems weakly motivated.
3. **Name for `r_use`.** Also confirm `r_5`/`r_6` (still unconfirmed from v5).
4. **Terminology across chapters.** Check whether the Chapter 6 figures label `¬Use ⊣ Use` as "undermines". That is correct only if `Use(y,w)` is an ordinary premise there.
5. **Explanatory paragraph.** The paragraph drafted for the v5 scoped-to-other-steps figure describes the ⋀ rule. Rewrite it once question 1 is settled.
