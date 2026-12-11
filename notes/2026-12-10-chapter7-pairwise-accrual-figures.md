# Chapter 7: ten pairwise accrual figures, the unresolved status, and the protocol-level question

December 10, 2026 (continues [the Cite predicate split](2026-12-09-chapter6-7-cite-predicate-split.md))

## Resume here

The user decided that **a protocol-level citation counts as High**, the same as an affected-component citation. This matches the JCDL triage (see below). **The v4 figures have not been updated for this decision yet.** Rows 5, 7 and 8 are still drawn as Medium, with the amber r₅/r₆ deadlock. The user asked Claude to slow down. Don't redraw anything until the user says how protocol-level should appear in the figures.

Open questions:

1. **How to draw protocol level as High.** The idea Claude raised but the user has not adopted is a generalised r₄: `CitationScopedTo(y,x,c,v) ∧ IsPartOf(w,v) ⇒ Use(y,w)`, with IsPartOf reflexive. A protocol-level citation is then scoped to x, and w is part of x. The other option is a separate rule for protocol-level scope. Undecided.
2. **The 70-publication human column.** Claude's 12-08 notes say "High only for an occurrence scoped to the affected step" matched the user's "Human risk assessent" column for all 70 publications. If that column rates protocol-level-only publications as Medium, treating protocol level as High departs from it. The user has not said whether this is so. Don't offer to recompute tier counts: the user says that analysis is finished.
3. **Row 1 (Affected × Affected)** has no r₅ lanes, at the user's request, so it has no ¬Use node either. Rows 2–4 show High partly through a defeated ¬Use. Whether row 1 should match them was not decided.
4. **A combined figure.** Shrinking the ten full panels onto one page makes the text unreadable. Claude suggested the full schema (`00-schema.png`) as a key plus ten compact panels. The user asked to see the full schema, but no compact panels were made.
5. **The table's Interaction column** predates r₆. The table has since been replaced by a figure (`fig:pairwise-interactions`, LaTeX given in the session using subfigure and `\ContinuedFloat`). The row 9 point that no-match citations are weaker evidence now has nowhere to go except the text.

## Decided this session

### Ten pairwise cases, numbered 1–10

Four occurrence types (Affected Component, Other Steps, Protocol Level, No Keyword Match) make 6 mixed pairs and 4 same-type pairs, so 10 in all. The user had counted 9 and was missing Affected × Affected. The numbering follows the user's table:

| # | Pair (c₁ × c₂) |
|---|---|
| 1 | Affected Component × Affected Component |
| 2 | Affected Component × Other Steps |
| 3 | Affected Component × Protocol Level |
| 4 | Affected Component × No Keyword Match |
| 5 | Other Steps × Protocol Level |
| 6 | Other Steps × No Keyword Match |
| 7 | Protocol Level × No Keyword Match |
| 8 | Protocol Level × Protocol Level |
| 9 | No Keyword Match × No Keyword Match |
| 10 | Other Steps × Other Steps |

c₁ is the occurrence named first in the title.

### Risk level = argument status of Use(y,w)

The user's test: a reasoning figure must show features that point to its risk level, and if it doesn't, the model is incomplete. Under the v3 rules, rows 2 and 5 looked the same (Use justified in both), so Medium had no formal meaning. The adopted reading uses grounded semantics:

- **High:** Use(y,w) is justified.
- **Medium:** Use(y,w) is unresolved (undecided). Arguments exist on both sides and nothing breaks the tie (as in the Nixon diamond).
- **Negligible:** Use(y,w) is defeated.

To make Medium formal, v4 adds a mirror rule and a preference:

- `r₆(y,x,c,w): Cite(y,x,c) ∧ IsPartOf(w,x) ⇒ ¬Use(y,w)` (citing x doesn't establish that every part was used);
- `r₄ > r₆`, with r₅ and r₆ unranked.

r₆ is per occurrence and has no ⋀, so the "pairwise suffices" argument still holds. It resembles the 12-07 single-occurrence High draft.

### The issue that emerged: protocol level

v4 made a protocol-level citation the same as a no-match citation (both a bare r₅/r₆ deadlock). The user was uneasy about that. In the user's schema (`defeasible-reasoning-v4/protocol-level-citation.png`), a protocol-level citation strengthens Use(y,x), as `r₄(y,x,c,x)`. The user named two choices: protocol level equals affected components, or protocol level ranks below them. The user chose to **treat protocol level as High** ("it's just weird, but we can have protocol-level citation as high").

**Support from JCDL 2024** (`resources/3677389.3702526.pdf`, Figure 6, Approach-KW Stage 3):

- **Q4:** if *any* context has a risk-elevating keyword, the publication is High. Table 1 lists the "General citation" cluster (protocol level) alongside Boltzmann and Python script.
- **Q5:** if *all* contexts have risk-reducing keywords (other steps), it is Negligible. Otherwise it is Medium.

The any/all asymmetry mirrors the model: one strengthener is enough for High, while Negligible needs every occurrence to be undercut.

**Row 5 discussion (Other × Protocol).** If occurrences are independent, the other-steps citation removes only its own argument, so the protocol-level citation still carries the risk. The user agreed. A shared, occurrence-free Use(y,x) premise for r₅ would let one other-steps occurrence wipe out the protocol-level support (the cross-occurrence effect rejected on 12-08).

### Paragraph drafts (user is editing)

- **Lead paragraph:** "Figure~\ref{fig:pairwise-interactions} shows the reasoning schemas of the ten pairwise combinations… High = justified, medium = unresolved, negligible = defeated", plus a colour-convention sentence.
- **Three treatments of protocol level:** equal to no match (discards information), intermediate (needs more than grounded semantics), equal to affected components (adopted).
- **"Intermediate" paragraph, final edit.** An affected-component citation makes Use(y,w) justified, and a no-match citation leaves it unresolved. Grounded semantics has no status between these, so an intermediate rank would need gradual semantics. That would give strengths such as affected 1.0, no match 0.5, and protocol level in between. Optional closing sentence: rejected because the weights are arbitrary and arguments would accrue.

Claude's worked example used the weighted h-categorizer with weights affected 1.0, protocol 0.8, bare r₅/r₆ 0.5. Use/¬Use degrees came out: row 9 0.31/0.31, row 7 0.52/0.27, row 8 0.54/0.24, row 4 0.67/0.25. Drawbacks: the weights are arbitrary, High is no longer crisp, and support accrues (row 8 > row 7), which contradicts the pairwise principle.

### Citations

- Amgoud & Ben-Naim 2013, SUM, LNCS 8078, 134–147, DOI **10.1007/978-3-642-40381-1_11** (verified).
- Baroni, Rago & Toni 2019, IJAR 105, 252–286. DOI believed to be 10.1016/j.ijar.2018.11.019 but **not verified**. AAAI 2018 version: 10.1609/aaai.v32i1.11544.
- Others suggested, page numbers from memory: Besnard & Hunter 2001 (h-categorizer), Cayrol & Lagasquie-Schiex 2005, Amgoud et al. IJCAI 2017 (weighted h-categorizer), Bonzon et al. AAAI 2016, Dung 1995, Prakken 2010, Pollock 1995 and Prakken ICAIL 2005 (accrual).

### Figure style (from the user's review of v2 figure 01)

- Title only, in Title Case. "Match", never "hit".
- No tier or explanation text, no lane labels, no floating c tags.
- Defeated is dashed red, and the legend says just "defeated".
- Justified conclusions are black.
- The top row is aligned, and the legend is compact.

Recorded in memory as `feedback-accrual-figure-style`.

## Files

- `scripts/generate_accrual_rule_figures_v2.py`: v2 figure 01 restyled. Takes an optional figure-number argument. "no-hit" renamed to "no-match" (files renamed with `git mv`).
- `scripts/generate_accrual_rule_figures_v3.py` → `output/accrual-rules-v3/`: 10 figures, 01–10, in the new style, without r₆.
- `scripts/generate_accrual_rule_figures_v4.py` → `output/accrual-rules-v4/`: 10 figures with r₆, colour by status (black, amber dotted, red dashed), and `00-schema.png` (row 0 = full schema for one occurrence c). `manifest.csv` has a `use_status` column. Bug fixed: the `defeated` style's `fill=white` on L-shaped paths hid ¬Use, so arrows now use the unfilled `defline` style.
- None of this is committed.
