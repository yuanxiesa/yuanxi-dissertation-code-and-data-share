# Chapter 7: the four mixed-keyword cases decided, all 70 accrual cards re-rendered

December 11, 2026, evening (continues [protocol-level as no match](2026-12-11-chapter7-protocol-level-as-no-match.md))

## Resume here

- **The accrual cards are final for now.** All 70 were re-rendered with the decisions below. Next session we pick up from here, on the chapter section "Assessment of publications that need accrual". The outline offered on 12-11:
  1. Counts.
  2. The cases that moved from Medium to High: mixed affected + other steps, explained by figure (b).
  3. Protocol-level publications.
  4. Example cards.
- **Nothing from this session is committed:** `scripts/generate_accrual_cards_v2.py`, the 70 PNGs, `manifest.csv`, `human-vs-model.csv`, and both notes. Ask before committing.
- **Pace.** One point at a time. Show a result, then let the user decide.

## The question: one context that matches two kinds of keyword

19 of the 132 citation contexts match more than one keyword type. They come from 17 of the 70 publications:

| Keyword types in one context | Contexts | Publications |
|---|---:|---:|
| Affected Component + Other Steps | 13 | 11 |
| Other Steps + Protocol Level | 5 | 5 |
| Affected + Other + Protocol | 1 | 1 (Neuhaus 2019) |

The model resolves every combination, because a context is one citation c:

- An affected keyword gives r₄, which beats r₆: Use(y,w) is justified.
- Otherwise, an other-steps keyword gives u₄, which undercuts r₅: Use(y,w) is defeated.
- Otherwise (protocol keyword only, or no match): Use(y,w) is unresolved.

So each context has **one deciding kind**: affected > other steps > protocol/no match.

Protocol level was the thorny one. It is the lowest tier, the same as no keyword match. The old cards counted a protocol keyword as a *separate* no-match citation, and that quietly lifted it to a weak strengthener that blocked Negligible.

**User decision:** in a mixed context, protocol level counts as no keyword, so the other-steps keyword wins.

## Effect on the 20 publications with a mixed or protocol-level context

Only four verdicts change.

| Group | Publications | Verdict | Silver standard |
|---|---|---|---|
| Changed (Medium → Negligible) | Yu 2020, Kang 2022 | Negligible | not at risk ✓ (were ✗) |
| | Rouhani 2019, Chang 2022 | Negligible | at risk ✗ (were ✓) |
| Stay High | Matsuo 2015, Matsuo 2016, Tsujita, Era 2019, Neuhaus 2019, Salib, Spaltenstein, Hilton, Del Valle, Tzirakis & Alberti | High | at risk ✓ |
| | Mandelare, Hiranrat | High | not at risk ✗ |
| Stay Medium | Wang 2019, Tran 2018, Tsui 2019, Nielson 2021 | Medium | at risk ✓ |

- **Yu and Kang** cite the chemical-shift equation in "shielding tensor" boilerplate.
- **Rouhani and Chang** describe the NMR calculation method. The Zheng et al. (2024) alternative (the amber box) would get these two right as High.

## Cards re-rendered (`scripts/generate_accrual_cards_v2.py`, no arguments)

- **Logic:** one deciding kind per context (as above).
- **Labels:**
  - Mixed context: "Other Steps and Protocol-Level Citation (the protocol-level keyword is counted as no keyword match)" (option 1).
  - Protocol-only context: "Protocol-Level Citation (counted as No Keyword Match)".
  - The "resolving power" wording is removed.
- **Reasoning text** for a single mixed context: "That context also contains a protocol-level keyword, which is counted as no keyword match. Within one citation, the other-steps [affected-component] keyword decides."
- **Fixed:** the "1 contexts" typo.
- **Tiers:** High 20, Medium 20, Negligible 30.
- **Regenerated:** `manifest.csv` and `human-vs-model.csv`.
- `case-requires-attention/` still holds versions A and B of the four cards, for reference.

**Against the silver standard** (High and Medium count as at risk):

| Model verdict | At risk | Not at risk | Total | Accuracy |
|---|---:|---:|---:|---:|
| High | 15 | 5 | 20 | 75.0% |
| Medium | 11 | 9 | 20 | 55.0% |
| Negligible | 10 | 20 | 30 | 66.7% |
| Total | 36 | 34 | 70 | 65.7% |

The overall accuracy is unchanged. The `tab:ch7-accrual-confusion-matrix` LaTeX table the user drafted earlier needs the Medium and Negligible rows updated to these numbers.

## Known card issues, left as they are (user decision)

The Neuhaus et al. (2019) card (`040_10.1021_acs.jnatprod.9b00416.png`) has two issues:

1. The reasoning doesn't mention the other-steps keyword (DFT) in the same context. The verdict, High, is correct.
2. The amber "Alternative assessment" box says the protocol-level reading "would put the publication at high risk", but the card is already High, so the box adds nothing. The same applies to any High card with a protocol keyword.

If these are fixed later, the changes go in `explanation()` and in the `ALTERNATIVE` condition in `card_tex()`.
