# Chapter 7: occurrence-level undercuts and pairwise accrual

December 8, 2026 (continues [the scope predicate arity session](2026-12-08-chapter7-scope-predicate-arity.md))

## Resume here

Write up the theoretical analysis of accrual: pairwise interactions, why three-way interactions reduce to pairs, and the precise tier definitions (all below). The LaTeX table of pairwise interactions is drafted (see below). The user handles the chapter text; Claude updates figures only. The chapter TeX has not been changed.

Open questions:

1. **Protocol level vs. no hit.** Under the current rules they behave identically for `UP(w,y)`: each contributes only its `r_5` instance. `CitationScopedTo(y,x,c,x)` yields `Use(y,x)`, which bears on `UP(x,y)`, not `UP(w,y)`. Either accept this and say so, or add a rule `Use(y,x) ∧ IsPartOf(w,x) ⇒ Use(y,w)` or a preference ordering.
2. **Chapter 6 text** still defines `r_1(y,x)`, `r_2(y,x)` and `u_1`–`u_3` with two arguments. The v5 figures now use occurrence-level forms (below).
3. **Figure label** `fig:background-citation-undermine` should become `...-undercut`.
4. The superseded High draft is in `output/accrual-rule-old/` (renamed by the user from `accrual-rule-drafts`).

## Decided this session

### CitationScopedToOther is an undercutter

The v5 ⋀ rule (`r_5`: ScopedToOther ⇒ ¬CitationScopedTo; `r_6`: ⋀ ⇒ ¬Use) and the `¬Use(y,w)` node are dropped. No rule priorities are needed.

```
r_4(y,x,c,w):  CitationScopedTo(y,x,c,w)            ⇒ Use(y,w)
r_5(y,x,c,w):  Cite(y,x,c) ∧ IsPartOf(w,x)           ⇒ Use(y,w)
u_4(y,x,c,w):  CitationScopedToOther(y,x,c,w)        ⇒ ¬r_5(y,x,c,w)
u_5(y,x,c):    BackgroundCitation(y,x,c)             ⇒ ¬r_2(y,x,c)
r_3(y,w):      Use(y,w) ∧ U(w)                       ⇒ UP(w,y)
```

**Why `Cite(y,x,c)`.** A publication-level `r_5(y,x,w)` with `Cite(y,x)` was tried first. The user objected to `c` in a rule name whose premises have no occurrence. But with a publication-level `r_5`, one other-step citation blocks the citation-to-use inference for every occurrence. That misclassified 15 publications against the user's "Human risk assessent" column in [the pattern CSV](../results/chpt7-accrual-keyword-to-visual-patterns.csv): other + no hit (9), other + protocol (4) and other + protocol + no hit (2) came out Negligible instead of Medium. Giving `Cite` an occurrence argument puts `c` in `r_5`'s premise, the same way `r_4` gets its `c`, and matches the human column for all 70 publications.

### Figure conventions

- Draw a defeater as **one instance** (a single box with `c`). Never draw a stack of boxes or an "each/any `c ∈ C(y,x)`" label: the reasoning is defeasible, so one instance suffices.
- Use `c_i` only when a figure has several occurrences; otherwise use plain `c`.

### All v5 figures are occurrence-level

Every figure in [defeasible-reasoning-v5](../output/defeasible-reasoning-v5/) has its own `*-v5.tex` source, rendered by `python3 scripts/generate_reasoning_diagrams.py --v5`. The renumber and copy-from-v4 paths are gone.

- `r_1(y,x,c)` and `r_2(y,x,c)` take `Cite(y,x,c)` as premise. `r_3(y,x)` is unchanged, because `Use(y,x) ∧ U(x)` does not depend on the occurrence.
- Undercut labels: `u_1(y,x,c)` for AwareOfProblem, `u_2(y,x,c)` for Review, `u_3(y,x,c)` for IntroOnly, `u_5(y,x,c)` for BackgroundCitation. The defeaters `Review(y)`, `IntroOnly(y,x)` and `AwareOfProblem(y,x)` keep their arguments, but the undercutter names carry `c`, because each blocks one rule instance.
- `scoped-to-other-steps` shows `CitationScopedToOther(y,x,c,w)` undercutting `r_5(y,x,c,w)`. `rules-of-accrual` shows the three tiers.

## Accrual: the theoretical analysis

The user asked for interactions derived from the rules, not counts of empirical combinations. The user's hand sketch (default + other-step → Negligible, with rebuttal) was a thinking aid, not a specification.

### Pairwise interactions ([accrual-rules-v2](../output/accrual-rules-v2/), `scripts/generate_accrual_rule_figures_v2.py`)

| # | Pair (c₁ × c₂) | Interaction | Result |
|---|---|---|---|
| 1 | other × affected | no conflict: `u_4` undercuts only `r_5(y,x,c_1,w)`; nothing attacks `r_4(y,x,c_2,w)` | High |
| 2 | protocol × affected | no accrual: both support `Use(y,w)`, the support does not add up, `r_4` suffices | High |
| 3 | no hit × affected | no accrual (as 2) | High |
| 4 | other × protocol | partial undercut: `r_5(y,x,c_1,w)` undercut, `r_5(y,x,c_2,w)` stands | Medium |
| 5 | other × no hit | partial undercut (as 4) | Medium |
| 6 | protocol × no hit | no accrual: two unattacked `r_5` instances | Medium |
| 7 | other × other | complete undercut: no argument for `Use(y,w)` remains | Negligible |

Pairs of the same supporting type (affected × affected, and so on) add nothing and are not drawn. [accrual-rules-v1](../output/accrual-rules-v1/) (`scripts/generate_accrual_rule_figures.py`) keeps the earlier figures of the 12 empirical combinations.

### Why there are no three-way interactions

Three properties of the rule set ensure that every case reduces to pairs:

1. No rule takes premises from more than one occurrence.
2. `u_4` attacks only the `r_5` instance of its own occurrence.
3. Nothing attacks `u_4` or `r_4`, so no argument is reinstated and there are no defeat chains.

Three-way effects would appear if property 3 failed, because reinstatement needs at least three arguments. Two ways that could happen:

- **Rebuttal with preferences.** Suppose an other-step citation concluded `¬Use(y,w)`, with `r_4 > r_o > r_5`. Then in other × no hit × affected, the affected-step argument defeats `¬Use`, and that reinstates the no-hit argument.
- **An undercutter of `u_4`.** Suppose some evidence could undercut `u_4` itself.

The undercut-only design keeps accrual decomposable. This is worth stating in the chapter.

### Precise tier definitions

Let A₄ be the undefeated arguments for `Use(y,w)` ending in `r_4`, and A₅ those ending in `r_5` that are not undercut.

| Tier | Definition | In terms of occurrences |
|---|---|---|
| High | A₄ ≠ ∅ | at least one occurrence scoped to `w` |
| Medium | A₄ = ∅, A₅ ≠ ∅ | none scoped to `w`; at least one not scoped to other components (protocol level or no hit) |
| Negligible | A₄ = ∅, A₅ = ∅ | every occurrence scoped to other components |

**To state openly:** High and Medium have the same justification status, because `Use(y,w)` and `UP(w,y)` are justified in both. The tiers differ by the type of the strongest surviving argument: direct evidence (`r_4`) or the default (`r_5`). Grounded semantics alone gives only two outcomes. A preference `r_4 > r_5` could label the strength, but it never decides a conflict.

### LaTeX table

The `tabularx`/`booktabs` table of the seven pairs, with label `tab:pairwise-accrual-interactions`, was drafted in the conversation. It uses full rule names such as `$r_5(y,x,c_1,w)$`.

## Other LaTeX supplied this session

- Figure blocks for `protocol-level-citation`, `scoped-to-other-steps` and `background-citation` (with `u_5`), in the chapter's style: `[h]`, `alt={...}`, no Part tags. The user copies PNGs from `output/defeasible-reasoning-v5/` into their working version of the thesis; `dissertation/` here is a reference copy.
- PDF/UA Part-tag wrapping of floats is deferred to one accessibility pass before final submission.
