# Chapters 6 and 7: two Cite predicates, and why pairwise accrual is enough

December 9, 2026 (continues [the undercut accrual session](2026-12-08-chapter7-undercut-accrual-session.md))

## Resume here

The user is writing the Chapter 7 text. Claude updates figures only. Two paragraphs were drafted this session (below). The user had not yet said whether they will use them as written.

Open questions:

1. **Background citation in accrual.** `u_5(y,x,c)` undercuts `r_2(y,x,c)`, whose conclusion is `Use(y,x)`. It does not undercut `r_5`, whose conclusion is `Use(y,w)`. The pairwise paragraph lists background citation as a defeater in the accrual analysis, so its route to `Use(y,w)` should be stated or checked. It still fits the "max over occurrences" argument, because it is occurrence-local.
2. **Figure label** `fig:background-citation-undermine` → `fig:background-citation-undercut`. Carried over from 12-08. The drafted paragraph already uses `-undercut`.
3. **Protocol level vs. no hit** (open question 1 of 12-08) is unresolved. Adding a rule across levels, or a preference ordering, would break the pairwise argument and must be checked again.

## Decided this session

### Cite(y,x) and Cite(y,x,c) are two predicates

- **Chapter 6** is the publication-level audit: `Cite(y,x)`, `r_1(y,x)`, `r_2(y,x)`, `u_1(y,x)`–`u_3(y,x)`. Review gets `u_2(y,x)`, matching the rule it blocks, even though `Review(y)` has no `x`. This convention applies to Chapter 6 only.
- **Chapter 7** is the citation-context-level audit plus accrual: `Cite(y,x,c)`, `r_2(y,x,c)`.
- **`r_1` stays publication-level even in Chapter 7.** It concludes `UP(x,y)` directly and plays no part in accrual for `w`. Its only undercutter, `AwareOfProblem(y,x)`, applies to the publication as a whole. `r_2` needs `c` because `BackgroundCitation(y,x,c)` holds for only one occurrence.
- **Bridge (for the user's paragraph):** `Cite(y,x,c) → Cite(y,x)` (strict). If every defeater applies to the publication as a whole, the two levels give the same verdicts. They diverge only when a defeater applies to one occurrence: `BackgroundCitation(y,x,c)` and `CitationScopedToOther(y,x,c,w)`.
- **Principle:** index a rule at the finest level at which any of its defeaters varies.

### Figures: defeasible-reasoning-v6

`python3 scripts/generate_reasoning_diagrams.py --v6` renders:

- `output/defeasible-reasoning-v6/chapter-6/`: awareness, citation-to-propagation, citation-use-propagation, introduction-only, review. Sources are `scripts/diagram-sources/*-chapter-6.tex`, made from the v5 sources by replacing `(y,x,c)` with `(y,x)`.
- `output/defeasible-reasoning-v6/chapter-7/`: background-citation, boltzmann, citation-use-propagation, protocol-level-citation, rules-of-accrual, scoped-to-other-steps. These use the v5 sources (`V6_CHAPTER_7`). The user removed the other four. The user said manual deletion would also have been fine.
- background-citation (with `u_5`) is Chapter 7 only.
- Pushed as commit `7e28b8b`.

## Drafted text

### Why Chapter 7 needs c (the user's opening, completed)

```latex
An important note here is that we will need to update the premise of $r_2$ from $\mathrm{Cite}(y,x)$ to $\mathrm{Cite}(y,x,c)$, which makes the rule $r_2(y,x,c)$, to incorporate the citation occurrence $c$. This was not necessary in~\ref{chpt:defeasible-reasoning-part-i} because we consider a publication as a whole: every defeater there, such as $\mathrm{Review}(y)$ or $\mathrm{AwareOfProblem}(y,x)$, holds or fails for the publication as a whole, so it blocks every citation of $x$ in $y$ alike. However, in this chapter, leaving out citation occurrence would let a defeater that holds for only one occurrence, such as a background citation, undercut $r_2$ for every citation of $x$ in $y$, including occurrences that do report using $x$. Indexing by $c$ confines each undercut to the occurrence that triggers it. The two levels are linked by the strict rule $\mathrm{Cite}(y,x,c) \rightarrow \mathrm{Cite}(y,x)$: a publication cites $x$ exactly when at least one of its citation occurrences does. The conclusions of~\ref{chpt:defeasible-reasoning-part-i} therefore still hold whenever every defeater applies to the publication as a whole. The two levels diverge only when a defeater applies to a single occurrence, as $\mathrm{BackgroundCitation}(y,x,c)$ and $\mathrm{CitationScopedToOther}(y,x,c,w)$ do.
```

Claude first wrote "The same applies to $r_1$" and then removed it (see above).

### Why pairwise interactions are enough

The user rejected the draft explanation ("pairwise interactions already able to explain the more complex cases") as unsupported. The replacement argument:

- Each occurrence contributes a level: scoped to `w` → High (`r_4`); protocol level or no hit → Medium (`r_5` unattacked); scoped to other steps → Negligible (`r_5` undercut by `u_4`).
- The tier of a publication is the maximum over its occurrences.
- Taking a maximum is associative, so an n-way case equals combining pairs one at a time.
- This rests on three properties: no rule across occurrences, no rule priorities, and undercutters that are local to an occurrence. It complements the 12-08 note's "no reinstatement" argument.

```latex
We analyzed the two-way interactions between two strengtheners (Figures~\ref{fig:boltzmann-strengthener} and~\ref{fig:protocol-level-citation}) and two defeaters (Figures~\ref{fig:scoped-to-other-steps} and~\ref{fig:background-citation-undercut}). Higher-order interactions do not need separate treatment, and the reason lies in the structure of the rules. Every rule instance and every undercutter is indexed by a single citation occurrence $c$: no rule combines premises from different occurrences, and no rule takes priority over another. Each occurrence therefore contributes to $\mathrm{Use}(y,w)$ independently of the others. The pairwise analysis shows how these contributions combine. Support does not add up: two strengtheners yield no more than the stronger one alone. An undercutter blocks only the rule instance of its own occurrence and leaves the instances of other occurrences intact. The risk level of a publication is therefore the highest level contributed by any of its occurrences. Because taking the highest level is associative, the outcome of three or more occurrences equals the outcome of combining them two at a time. Any configuration of occurrences thus reduces to the pairwise cases.
```
