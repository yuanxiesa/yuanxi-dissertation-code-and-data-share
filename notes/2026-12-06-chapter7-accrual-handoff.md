# Chapter 7 accrual analysis handoff

December 6, 2026

## Resume here

Use the existing keyword dictionaries to classify each citation context among the 70 accrual publications by its hits: risk-elevating only, risk-reducing only, both, or no hit. Ask GPT-6.0-Sol in Codex to apply the keyword-based procedure and summarize the combinations observed within publications. Use this summary to guide the human analysis of how contexts interact. After the human analysis, have GPT-6.0-Sol perform the corresponding interaction analysis and compare the two analyses to formulate accrual rules.

A keyword hit is the basis for the initial classification. Whether the context establishes a strengthener or defeater premise is a question for the interaction analysis. The earlier reference to six schemas was set aside as the basis for classification.

The [initial card manifest](../output/accrual-assessment-cards/manifest.csv) covers 70 publications and 132 citation contexts. The cards have blank publication-level verdicts. The 70 include 40 publications with multiple citation contexts and 30 with multiple hits in one context. The other 121 of the 191 at-risk publications have one context with at most one hit and follow the non-accrual procedure. A copy edit giving these counts was supplied in chat for use in the working draft.

## Figure and draft status

The [other-steps figure](../output/defeasible-reasoning-v4/scoped-to-other-steps.png) was updated and visually checked. It shows the direct defeasible rule from exclusion of the averaging step from citation scope to non-use, which undermines the use premise. The dissertation image copy was updated. The [background citation figure](../output/defeasible-reasoning-v4/background-citation.png) shows an undercut of the citation-to-use inference.

The local Chapter 7 TeX checked in this session was identified as an older draft. Use the working draft for future manuscript edits. The accrual card rebuild, keyword-pattern summary, human review, independent AI interaction analysis, and comparison were left pending.

## December 7 card approval

The updated Chapter 7 draft describes independent keyword classification of each citation context, followed by a summary of the class combinations within publications. The December 7 sample card was approved. A citation scoped to the affected Python script is a case of a citation scoped to an affected step. Reuse the Boltzmann-weighted averaging support diagram with `w` denoting the script. The citation needs to connect that script to the authors' averaging. Use the keyword categories to flag potential roles and leave publication verdicts blank for human review.

[Approved Hiranrat publication card preview](../output/accrual-assessment-cards/previews/hiranrat-keyword-classification.png)

For the script case, `U(w)` states that the script is unreliable. It is a joint premise with `Use(y,w)` in the defeasible inference via `r_{2b}(y,w)` to `UP(w,y)`.

## Approved cards and keyword-class summary

The [generated card manifest](../output/accrual-assessment-cards/manifest.csv) covers 70 publications and 132 citation contexts. The publication verdicts are blank. The [keyword-pattern report](../results/chpt7-accrual-keyword-patterns.json) preserves the per-context hits and all 13 combinations of context classes within publications.

The context counts are 18 risk-elevating only, 51 risk-reducing only, 19 both, and 44 no hit. Twenty publications contain both cue types somewhere. Seventeen have at least one context with both types, and three have the two cue types only in separate contexts.
