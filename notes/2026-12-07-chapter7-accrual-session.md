# Chapter 7 accrual analysis handoff

December 7, 2026

## Resume here

Discuss the [version 1 accrual rules](accrual-rules-v1.md) against the citation contexts. The rules make sense as a first pass and give provisional estimates for all 70 publications. Human review of the interactions is pending. After that review, the chapter calls for an independent AI analysis and a comparison of the two readings.

## Approved cards

- The [Hiranrat preview](../output/accrual-assessment-cards/previews/hiranrat-keyword-classification.png) shows the complete card for one publication. It was approved before the full batch was regenerated.
- The [card manifest](../output/accrual-assessment-cards/manifest.csv) covers 70 publications and 132 citation contexts. Each context is classified independently, and publication verdicts are blank.
- A citation scoped to the affected Python script is a case of a citation scoped to an affected step. Reuse the same support diagram. In the script case, `w` denotes the script, and its unreliability `U(w)` is a joint premise with `Use(y,w)` in the defeasible propagation inference. A script keyword flags this case for review. The citation needs to connect the affected script to the authors' averaging.
- Background citation is a defeater that undercuts citation-to-use. Its keyword cell is blank in the chapter table, so the matcher does not assign the category automatically.

## Summaries and rules

- The [keyword-class summary](../results/chpt7-accrual-keyword-patterns.json) records 18 elevating-only contexts, 51 reducing-only contexts, 19 with both, and 44 with no hit. There are 13 combinations of context classes across publications.
- The [per-keyword pattern summary](../results/chpt7-accrual-keyword-to-visual-patterns.json) is the basis for version 1. It counts each keyword occurrence under its base visual and one default inference for each context with no hit. It yields 31 publication patterns, all with at least two counted instances. The earlier [rendered-diagram count](../results/chpt7-accrual-base-visual-patterns.json) counts each diagram shown, which can represent several hits of the same type in one context.
- Version 1 assigns **negligible risk** when every context has only other-step hits, **high risk** when there is an affected-step hit and no other-step hit, and **medium risk** for the remaining patterns. The totals are 26 negligible risk, 38 medium risk, and 6 high risk. Cue presence determines the estimate. Repeated hits describe the pattern.

## Model and software

- Main Codex session model was GPT-6.2 Sol (`gpt-6.2-sol`). The independent keyword-classification and summary checks used GPT-6 Sol (`gpt-6-sol`, referred to as GPT-6.0-Sol in the draft).
- Codex CLI version **0.174.0**, confirmed in this session's metadata and by `codex --version`. Chapter 7 separately records version 0.173.0 for the earlier non-accrual card run.
