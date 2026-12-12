# Chapter 7: protocol-level citations, six pairwise figures, and accrual cards v2

December 11, 2026 (continues [the pairwise accrual figures](2026-12-10-chapter7-pairwise-accrual-figures.md))

## Resume here

1. **Script state.** `scripts/generate_accrual_cards_v2.py` contains an edit the user stopped before it was rendered. The edit changes two things:
   - Wording: "keyword lacks resolving power".
   - Logic, now the default: each context has one deciding kind (affected > other steps > protocol-only/no match), so a protocol keyword beside an other-steps keyword adds nothing.

   The user then decided to **keep the phrasing "counted as No Keyword Match"**. Revert the wording to that phrase before re-rendering. The cards on disk (`output/accrual-assessment-cards-v2/001–070`) still come from the *earlier* logic.
2. **Open question for the user.** For the four single-context cases (Chang, Kang, Yu, Rouhani), a protocol keyword shares the context with an other-steps keyword. Should they be version B (Negligible), and with which label? Proposed labels:
   - "Other Steps and Protocol-Level Citation (the protocol-level keyword is counted as no keyword match)"
   - "Other Steps (also contains a protocol-level keyword)"

   Both versions are rendered in `output/accrual-assessment-cards-v2/case-requires-attention/`.
3. After the user decides, re-render all 70. This also fixes the "1 contexts" typo in the single-context cards already on disk. Then regenerate `manifest.csv` and `human-vs-model.csv`.

**Pace.** The user said "you are way faster than I do" and asked Claude to wait. Show a result, then let the user decide. Don't chain re-renders.

## Model decisions

### A protocol-level citation is a plain Cite(y,x,c) (final)

There is no special predicate or rule. The rules are those the v4/v5 accrual figures draw:

- r₄(y,x,c,w): CitationScopedTo ⇒ Use(y,w)
- r₅(y,x,c,w): Cite(y,x,c) ∧ IsPartOf(w,x) ⇒ Use(y,w)
- r₆(y,x,c,w): Cite(y,x,c) ∧ IsPartOf(w,x) ⇒ ¬Use(y,w)
- u₄ undercuts r₅
- Preference: r₄ > r₆; r₅ and r₆ unranked.

A protocol-level citation therefore leaves Use(y,w) unresolved: Medium. The user finds this intuitive. Knowing that y used the protocol leaves open whether y used the affected component.

The road to this decision:

1. **12-10:** the user decided protocol level = High.
2. **Reversed today.** CitationScopedTo(y,x,c,x) instantiates r₄ to Use(y,x), not Use(y,w). So in the current rules a protocol-level citation already behaves like no match.
3. **Bridge rule Use(y,x) ∧ IsPartOf(w,x) ⇒ Use(y,w), preferred over r₆:** rejected as too complicated. Under last-link ordering a bare citation reaches it too, via r₂.
4. **The user's path through Use(y,x)** (CitationScopedTo(y,x,c,x) ⇒ Use(y,x) ⇒ ±Use(y,w)): drawn in `output/accrual-rules-v5-drafts/`. Every variant breaks a row, because Use(y,x) has no c:
   - Option A (new r₇/r₈): row 10 comes out Medium, because r₂ + r₇ escape u₄.
   - Option B (r₅/r₆ from Use(y,x)): row 5 comes out Negligible, because one u₄ kills the shared r₅.
5. **Use(y,x,c)** fixed both rows: r₂ ⇒ Use(y,x,c), a new r₇ for the protocol step, and r₅/r₆ from Use(y,x,c). The user rejected it as "too complicated" and went back to plain Cite(y,x,c).

The user said the drafts are useful, possibly for the promised appendix, so they are kept.

### Chapter text (the user's, in `dissertation/chapters/7-contribution-4.tex`)

- A paragraph says: "A major departure from \textcite{zheng_jcdl_2024} … protocol-level … no longer considered risk-elevating … modeling choices for CitationScopedTo(y,x,c,x) have implications for other parts of the model". A footnote promises an appendix.
- `fig:pairwise-interactions` shows **six** pairs of three types: Affected Component, Other Steps, No Keyword Match. Six is correct: 3 same-type pairs + 3 mixed pairs.
- The correct citation key is `zheng_jcdl_2024`.

## Figures

- **`output/accrual-rules-v5/`**, from `scripts/generate_accrual_rule_figures_v5.py`. It reuses the v4 drawing code; only the row set and numbering are new.
  - 00: schema
  - 01 Affected×Affected, 02 Affected×Other, 03 Affected×No Match: High
  - 04 Other×No Match, 05 No Match×No Match: Medium
  - 06 Other×Other: Negligible

  A status line was added under each title, at the user's request: "UP(w,y) justified, at High Risk" / "unresolved, at Medium Risk" / "defeated, at Negligible Risk". This is recorded in the figure-style memory.
- **`output/accrual-rules-v5-drafts/`**, from `scripts/generate_accrual_rule_figures_v5_drafts.py`: the Use(y,x) Option A/B drafts. Keep them.
- **`output/accrual-rules-v4/`**: checked as correct and accepted by the user. Superseded by v5 for the chapter.
- **LaTeX given to the user**, now in the chapter:
  - The two-part float `fig:pairwise-interactions`: subfigures a–c, then `\ContinuedFloat` d–f, height 0.27\textheight, files under `img/accrual-rules/`, with alt text. It needs `subcaption`.
  - Rules and defeaters tables (`tab:ch7-rules`, `tab:ch7-defeaters`). These were drafted for the Use(y,x,c) version, which has since been dropped, so they would need reverting to the plain-Cite rules if used.

## Accrual assessment cards v2

The cards are made by `scripts/generate_accrual_cards_v2.py`:

- no arguments: all 70 publications
- `DOI ...`: selected publications
- `--attention`: both versions of the four cases

Output goes to `output/accrual-assessment-cards-v2/`, with `manifest.csv` and `human-vs-model.csv`.

**Card design (approved through samples)**

- **Header:** citation label, title, DOI.
- **Contexts:** text with keywords highlighted (affected green, other steps red, protocol level amber) and an italic type label. The per-context diagrams are dropped.
- **Protocol-level contexts:** an amber box under the context reads: "**Alternative assessment.** Zheng et al. (2024) treated protocol-level citations ("general citations") as risk-elevating. Under that rule, this context would put the publication at **high risk**. That assessment is more conservative: it flags more publications so as to miss fewer that are truly at risk (fewer false negatives)." The user removed a sentence about "a new formalization" as confusing.
- **Reasoning:** plain language, no rule names. It tallies the contexts by kind: "Contexts of the same kind repeat the same argument, so only the kinds need comparing." It then shows the two-way figure for the kinds present.
  - **Three kinds** (5 publications) show figures 2, 3 and 4: the two justified pairs first, the unresolved pair last. They close with: "Two of the three pairs are at **high risk**. The third pair (Other Steps × No Keyword Match) stays unresolved because nothing in that pair defeats the argument that the affected component was not used. In this publication, the citations that point to the affected component do defeat that argument. So the high-risk result stands."
  - The user chose pairwise figures plus text over a three-lane figure, to stay consistent with the claim that two-way interactions suffice. The user asked for the text to be as easy to understand as possible.
- **Verdict:** "High/Medium/Negligible risk: UP(w,y) is justified/unresolved/defeated."

**Mapping from context kinds to figures (70 publications)**

| Kinds present | Figure | Publications |
|---|---|---:|
| Affected only | 1 | 3 |
| Affected + Other | 2 | 9 |
| Affected + No Match | 3 | 3 |
| Other + No Match | 4 | 15 |
| No Match only | 5 | 9 |
| Other only | 6 | 26 |
| All three | 2, 3, 4 | 5 |

## Evaluation against the silver standard

The two-level human labels come from `data/DOI-10-13012-b2idb-4610831_v3/silver_standard.csv`. For accuracy, High and Medium count as "at risk" and Negligible as "not at risk". The cards as currently rendered put the four cases in Medium.

| Model verdict | At risk | Not at risk | Total | Accuracy |
|---|---:|---:|---:|---:|
| High | 15 | 5 | 20 | 75.0% |
| Medium | 13 | 11 | 24 | 54.2% |
| Negligible | 8 | 18 | 26 | 69.2% |
| Total | 36 | 34 | 70 | 65.7% |

If the four become Negligible:

- Medium: 11 / 9 / 20 (55.0%)
- Negligible: 10 / 20 / 30 (66.7%)
- Overall: still 65.7%. The four split two and two in the silver standard.

The verdicts also match the user's three-level "Human risk assessent" column in `results/chpt7-accrual-keyword-to-visual-patterns.csv` for all 70.

The user gave a LaTeX table in the Table 6.1 style: `tab:ch7-accrual-confusion-matrix`.

## The four single-context cases (open)

| Publication | Context | Silver label |
|---|---|---|
| Yu et al. (2020) | CC72: "NMR chemical shift" in a symbol definition + DFT/basis set | not at risk |
| Kang et al. (2022) | CC367: "NMR chemical shift" in a symbol definition + DFT/basis set | not at risk |
| Rouhani (2019) | CC92: "DFT … NMR chemical shift calculations [48–52]" | at risk |
| Chang et al. (2022) | CC268: "GIAO NMR calculation method" | at risk |

**Formalization:** this is one citation, its r₅ is undercut and r₆ stands, so the result is Negligible (version B). The current cards treat the protocol keyword as a separate no-match citation, giving Medium (version A). Each version gets 2 of the 4 right.

Claude pointed out the limits of the keyword match: it doesn't attach the keyword to a specific reference, doesn't know the keyword's role in the sentence, and DFT/GIAO don't exclude w. The user said this isn't necessary to pursue: treat the keyword match as a very crude approximation.

**Wording explored**

- The user noted the problem: a context *with* a keyword match can't be called "no keyword match". Without a protocol-level keyword, only the other-steps keyword matters.
- Claude offered three labels. The user suggested "lacks resolving power".
- Claude then claimed that a "No Keyword Match" figure title is explained by that wording. The user said this was **not right**.
- Looking at the cards, only **Nielson et al. (2021)** shows a figure whose title fits none of its contexts. Both of its contexts are protocol-only. Tran and Tsui also have genuine no-match contexts.
- **Final for now:** keep "counted as No Keyword Match", which is easy for people to understand.

**The other protocol-level publications are fine (Medium, all "at risk" in the silver standard)**

- Wang et al. (2019): protocol + other steps; no match.
- Tran et al. (2018): no match; other steps; protocol.
- Tsui et al. (2019): five no match; protocol.
- Nielson et al. (2021): protocol; protocol.

## Problems spotted in `7-contribution-4.tex` (reported, not fixed; the user writes the prose)

- Line 134: `Figures~\ref{}` is empty.
- Line 125: it references `fig:background-citation-undercut`, but the label is `fig:background-citation-undermine`.
- Line 125: "no rule takes priority over another" is no longer true (r₄ > r₆ works across citations; that cross-citation defeat is why the highest status wins). The same line has `UP(y,w)`, which should be `UP(w,y)`. It still counts protocol level among two strengtheners.
- Line 130: mixes Use and UP in the risk definitions.
- Lines 46–53: still use r₅(y,x,w) with Cite(y,x). r₆ and the preference r₄ > r₆ are never introduced in the chapter.
- Lines 28–42: the protocol-level figure (r₄(y,x,c,x) ⇒ Use(y,x)) conflicts with the plain-Cite decision.

Outline offered for "Assessment of publications that need accrual":

1. Counts.
2. The 14 cases that moved from Medium to High: mixed affected + other steps, explained by figure (b).
3. Protocol-level publications land in Medium.
4. Example cards.

## Still open

- The four cases: version and label (see Resume here).
- Committing today's work. Nothing from today is committed: the scripts (v5 figures, v5 drafts, cards v2), the outputs, and this note.

The four cases were later decided, and the cards re-rendered: see [the four-case session](2026-12-11-chapter7-accrual-cards-four-cases.md).
