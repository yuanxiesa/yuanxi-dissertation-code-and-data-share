# Chapter 7: v7 schemas, non-accrual cards v2, combined accuracy, protocol-level alternative

December 12, 2026 (continues [the four mixed-keyword cases](2026-12-11-chapter7-accrual-cards-four-cases.md))

## Resume here

- The chapter sections drafted in chat (the user edits the working thesis; `dissertation/` was not touched):
  - "Assessment of publications that need accrual" (part 1, counts and `tab:ch7-accrual-confusion-matrix`). Parts 2–4 of the outline were not drafted.
  - "Assessment of publications that do not need accrual" (rules, protocol-level change, `tab:ch7-non-accrual-confusion-matrix`, four card figures `fig:card-affected/other/nomatch/protocol`).
  - "Combined accuracy of the keyword approach on 191 publications" (`tab:ch7-combined-confusion-matrix`).
- **The protocol-level alternative below is NOT going in the draft (user, 2026-12-12): "I don't intend to complicate the draft."** This note keeps it for reference.
- Nothing from 12-11 or 12-12 is committed. Ask before committing.
- **Next steps (not started):**
  - Parts 2–4 of "Assessment of publications that need accrual": the Medium → High mixed affected + other-steps cases (figure (b)), the protocol-level publications, and example accrual cards.
  - The chapter still has to introduce r_6 and the preference r_4 > r_6 before the assessment sections, because the drafted text names them. The other text problems listed in the 12-11 note are still open.
  - The user is editing rule 1 for non-accrual publications in their working thesis (protocol level is no longer risk-elevating).

## Session log, 2026-12-12

1. **`fig:pairwise-interactions` label.** The two-part `\ContinuedFloat` figure already has `\label{fig:pairwise-interactions}` after the first caption. Panels have their own labels (`fig:pairwise-affected-affected` … `fig:pairwise-other-other`), and `\subref` gives the panel letter alone. The second float needs a label (`fig:pairwise-interactions-cont`) only for `\pageref`. The chapter's `Figures~\ref{}` is still empty.
2. **Accrual assessment, part 1** drafted (counts High 20 / Medium 20 / Negligible 30, confusion table with an "Agreement" column).
3. **v7 schemas** for non-accrual (below). The user asked to see the figures before anything else was done with them ("you moved a bit fast").
4. **Non-accrual issues** reviewed one by one. All were accepted as known limits or left to the user's text.
5. **Non-accrual cards v2**: samples, then all 121. The protocol-level cards carry the alternative box at the user's request.
6. **LaTeX** for the four sample cards (`img/assessment-cards-ch7/01–04-*.png`), the non-accrual section, the combined-accuracy section and three confusion tables, all with an "Accuracy" column. A caveat raised: `Chapter~\ref{chpt:...}` may print "Chapter Chapter 6".
7. **The protocol-as-High alternative** was computed, then kept out of the draft (below).
8. **The stacked-undercutter figure recreated** (below).

## Alt figure: stacked undercutter (reference only)

`output/defeasible-reasoning-alt/scoped-to-other-steps-stacked.png`, source `scripts/diagram-sources/chapter-7-scoped-to-other-steps-alt.tex`, rendered by hand: `pdflatex` plus `pdftoppm -r 220`. No generator renders it. It is recreated from the user's screenshot of 2026-12-08 at 3:52 pm and shows a stacked CitationScopedToOther(y,x,c,w), the label "any c ∈ C(y,x)", and u_4 undercutting r_5. The 12-08 original was replaced that day by the single-instance convention and was never committed. At the user's request it now shows status: r_5 dashed red, Use(y,w) and UP(w,y) defeated (dashed red), r_3 red, and a legend (defeated / defeasible inference / undercut). It has no title or status line. It is not a chapter figure: the single-box figure stays the convention.

## Defeasible reasoning schema v7

`scripts/generate_reasoning_diagrams_v7.py` → `output/defeasible-reasoning-v7/chapter-7/`:
`affected-component.png` (UP justified, High), `other-steps.png` (defeated, Negligible), `no-keyword-match.png` (unresolved, Medium). One occurrence c, same rules as the pairwise figures (r_4, r_5, r_6, u_4, r_4 > r_6). Protocol level uses the no-keyword-match figure. Background citation is not part of the keyword approach, so it has no figure. The user reviewed the three figures.

## Non-accrual cards v2

`scripts/generate_non_accrual_cards_v2.py` (no arguments = all 121; `--samples`; or DOIs).

- All 121: `output/non-accrual-assessment-cards-v2/` plus `manifest.csv` (kind, verdict, alternative, silver label). The old `output/non-accrual-assessment-cards/` is untouched.
- Samples for the chapter, renamed by hand: `output/non-accrual-card-previews-v2/01-Teixeira-and-Alvarenga-2016.png`, `02-Matsuo-et-al-2017.png`, `03-Elkin-et-al-2019.png`, `04-Chen-et-al-2021.png`. Re-running `--samples` writes number_DOI names alongside them.
- Protocol-level cards (Chen 2021, Hao 2020) are Medium and carry the amber Zheng et al. (2024) alternative box, same wording as the accrual cards.

User decisions on the non-accrual issues: the 61 no-match publications at Medium (40 not at risk) are fine; the affected-keyword overprediction (11 of 19 not at risk) is a known limit of keyword matching; the user rewrites non-accrual rule 1 (protocol-level is no longer risk-elevating) in the assessment section.

## Accuracy against the silver standard (High and Medium = at risk)

| Group | High | Medium | Negligible | Accuracy |
|---|---|---|---|---:|
| Accrual (70) | 15 / 5 | 11 / 9 | 10 / 20 | 65.7% |
| Non-accrual (121) | 8 / 11 | 22 / 41 | 14 / 25 | 45.5% |
| All (191) | 23 / 16 (59.0%) | 33 / 50 (39.8%) | 24 / 45 (65.2%) | 52.9% |

Cells are at risk / not at risk. Base approach (Chapter 6) on the same 191: all "at risk", 80 correct (41.9%). Keyword approach: recall for at risk 0.70 (56/80), precision 0.46 (56/122).

## Alternative: protocol-level counted as High (Zheng et al. 2024) — not in the draft

Rule: any publication with a protocol-level keyword in any context → High. Ten publications change:

- Medium → High: Wang 2019, Tran 2018, Tsui 2019, Nielson 2021, Hao 2020 (all at risk); Chen 2021 (not at risk).
- Negligible → High: Rouhani 2019, Chang 2022 (at risk); Yu 2020, Kang 2022 (not at risk).

All 191 under the alternative:

| Verdict | At risk | Not at risk | Total | Accuracy |
|---|---:|---:|---:|---:|
| High | 30 | 19 | 49 | 61.2% |
| Medium | 28 | 49 | 77 | 36.4% |
| Negligible | 22 | 43 | 65 | 66.2% |
| Total | 80 | 111 | 191 | 52.9% |

Accuracy is unchanged overall (52.9%) and in each group (accrual 65.7%, non-accrual 45.5%): Medium → High keeps the binary verdict, and the four Negligible → High cases split two right, two wrong. Recall rises 0.70 → 0.73 (58/80); precision stays 0.46. On this data accuracy cannot choose between the two treatments, which supports choosing on the reasoning.
