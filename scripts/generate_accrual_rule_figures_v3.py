"""Render rules-of-accrual v3: all ten pairwise interactions between occurrence types.

Same rules as v2 (generate_accrual_rule_figures_v2.py):

  r_4(y,x,c,w):  CitationScopedTo(y,x,c,w) => Use(y,w)
  r_5(y,x,c,w):  Cite(y,x,c) AND IsPartOf(w,x) => Use(y,w)
  u_4(y,x,c,w):  CitationScopedToOther(y,x,c,w) => not r_5(y,x,c,w)
  r_3(y,w):      Use(y,w) AND U(w) => UP(w,y)

Four occurrence types give 4*3/2 = 6 mixed pairs plus 4 same-type pairs = 10 figures.
Numbering follows the Chapter 7 table tab:pairwise-interactions (rows 1-10).
c_1 is the occurrence named first in the title.

v3 style (from the user's review of v2 figure 01): title only, no tier or resolution text, no
occurrence lane labels; defeated = dashed red; justified conclusions black; top-row boxes
(undercutter, scope box, U(w)) level; legend compact and lists only what the figure uses.

Usage: python3 generate_accrual_rule_figures_v3.py [row ...]   (no rows = all ten)
Output: output/accrual-rules-v3/.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

from generate_accrual_rule_figures import AFFECTED, NOHIT, OTHER, PREAMBLE, PROTOCOL, ROOT

OUTPUT = ROOT / "output" / "accrual-rules-v3"
TITLE = {AFFECTED: "Affected Component", OTHER: "Other Steps", PROTOCOL: "Protocol Level",
         NOHIT: "No Keyword Match"}
SLUG = {AFFECTED: "affected", OTHER: "other", PROTOCOL: "protocol", NOHIT: "no-match"}

# Table row -> (c_1, c_2)
ROWS = {
    1: (AFFECTED, AFFECTED),
    2: (AFFECTED, OTHER),
    3: (AFFECTED, PROTOCOL),
    4: (AFFECTED, NOHIT),
    5: (OTHER, PROTOCOL),
    6: (OTHER, NOHIT),
    7: (PROTOCOL, NOHIT),
    8: (PROTOCOL, PROTOCOL),
    9: (NOHIT, NOHIT),
    10: (OTHER, OTHER),
}

TOP = 0.75          # y of the top row: undercutter above lane 1, scope boxes, U(w)
LANE = [-2.8, -7.4]  # y of each occurrence lane; lane 1 is level with Use(y,w)
PRE = PREAMBLE.replace("draw=outgrey,text=outgrey", "draw=attackred,text=attackred", 1)


def tier(pair):
    if AFFECTED in pair:
        return "High"
    if all(p == OTHER for p in pair):
        return "Negligible"
    return "Medium"


def figure(pair):
    use_ok = tier(pair) != "Negligible"
    state = "justified" if use_ok else "defeated"
    title = rf"{TITLE[pair[0]]} $\times$ {TITLE[pair[1]]}"

    t = [PRE]
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] at (-15.4,{TOP + 2.0}) {{{title}}};")
    t.append(rf"\node[claim,{state}] (use) at (3.0,{LANE[0]}) {{$\mathrm{{Use}}(y,w)$}};")
    t.append(rf"\node[claim] (uw) at (9.0,{TOP}) {{$\mathrm{{U}}(w)$}};")
    t.append(rf"\node[conj] (and) at (9.0,{LANE[0]}) {{$\land$}};")
    t.append(rf"\node[claim,{state}] (up) at (13.2,{LANE[0]}) {{$\mathrm{{UP}}(w,y)$}};")
    t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
    t.append(r"\draw[line width=1pt] (uw.south) -- (and.north);")
    red = "" if use_ok else ",attackred"
    t.append(rf"\draw[inference{red}] (and.east) -- "
             rf"node[below=5pt{',text=attackred' if not use_ok else ''}] {{$r_3(y,w)$}} (up.west);")

    t.append(r"\coordinate (uses) at ([xshift=-0.6cm]use.south);")
    targets = ["use.west", "uses"]
    # Row 1 (Affected x Affected): r_4 decides on its own, so the r_5 lanes are not drawn
    # (user decision, 2026-12-10).
    lanes = [] if pair == (AFFECTED, AFFECTED) else list(enumerate(pair))
    bottom = LANE[1] - 1.8 if lanes else LANE[0] - 0.9
    for k, category in lanes:
        c = f"c_{k + 1}"
        y = LANE[k]
        undercut = category == OTHER
        t.append(rf"\node[claim] (cite{k}) at (-13.6,{y + 1.15:.2f}) {{$\mathrm{{Cite}}(y,x,{c})$}};")
        t.append(rf"\node[claim] (part{k}) at (-13.6,{y - 1.15:.2f}) {{$\mathrm{{IsPartOf}}(w,x)$}};")
        t.append(rf"\node[conj] (prem{k}) at (-10.3,{y:.2f}) {{$\land$}};")
        t.append(rf"\draw[line width=1pt] (cite{k}.east) -| (prem{k}.north);")
        t.append(rf"\draw[line width=1pt] (part{k}.east) -| (prem{k}.south);")
        path, pos = ("--", "") if k == 0 else ("-|", "pos=.25,")
        style, label = (",defeated", ",text=attackred") if undercut else ("", "")
        t.append(rf"\draw[inference{style}] (prem{k}.east) {path} "
                 rf"node[{pos}below=5pt{label}] {{$r_5(y,x,{c},w)$}} ({targets[k]});")
        if undercut:
            # Lane 1 is attacked from the top row; lane 2 from below, so no line crosses lane 1.
            end = targets[k]
            sign = 1 if k == 0 else -1
            frac = ".42" if k == 0 else ".72"
            t.append(rf"\coordinate (cut{k}) at ($(prem{k}.east)!{frac}!(prem{k}.east -| {end})"
                     rf"+(0,{0.25 * sign})$);")
            if k == 0:
                t.append(rf"\node[attack] (ev{k}) at (cut{k} |- 0,{TOP}) "
                         rf"{{$\mathrm{{CitationScopedToOther}}(y,x,{c},w)$}};")
                t.append(rf"\draw[attackline,attackred] (ev{k}.south) -- "
                         rf"node[right=5pt,rel,text=attackred] {{undercuts ($u_4$)}} (cut{k});")
            else:
                low = y - 2.45
                bottom = low - 0.7
                t.append(rf"\node[attack] (ev{k}) at ($(cut{k})+(0,-2.2)$) "
                         rf"{{$\mathrm{{CitationScopedToOther}}(y,x,{c},w)$}};")
                t.append(rf"\draw[attackline,attackred] (ev{k}.north) -- "
                         rf"node[right=5pt,rel,text=attackred] {{undercuts ($u_4$)}} (cut{k});")

    # Scope boxes for affected-step occurrences, in the top row.
    affected = [k for k, category in enumerate(pair) if category == AFFECTED]
    for k in affected:
        c = f"c_{k + 1}"
        if len(affected) == 2 and k == 0:
            # Second scope box sits to the left and joins Use(y,w) from above-left.
            t.append(rf"\node[support,justified] (aff{k}) at (-4.4,{TOP}) "
                     rf"{{$\mathrm{{CitationScopedTo}}(y,x,{c},w)$}};")
            t.append(r"\coordinate (usen) at ([xshift=-0.6cm]use.north);")
            t.append(rf"\draw[inference,supportgreen] (aff{k}.south) |- (usen |- 0,-1.0) -- (usen);")
            t.append(rf"\node[below=4pt,text=supportgreen] at (aff{k}.south |- 0,-1.0) "
                     rf"[xshift=2.6cm] {{$r_4(y,x,{c},w)$}};")
        else:
            t.append(rf"\node[support,justified] (aff{k}) at (3.0,{TOP}) "
                     rf"{{$\mathrm{{CitationScopedTo}}(y,x,{c},w)$}};")
            shift = "[xshift=0.3cm]" if len(affected) == 2 else ""
            t.append(rf"\draw[inference,supportgreen] ({shift}aff{k}.south) -- "
                     rf"node[right=5pt,text=supportgreen] {{$r_4(y,x,{c},w)$}} "
                     rf"({shift}use.north);")

    # Legend: only the marks this figure uses.
    items = [(r"\node[claim,justified,minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {};",
              "justified", "")]
    if OTHER in pair:
        items.append((r"\node[claim,defeated,minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {};",
                      "defeated", "text=attackred"))
    items.append((r"\draw[inference] (0,0) -- (1.4,0) coordinate (m-end); \coordinate (m) at (m-end);",
                  "defeasible inference", ""))
    if OTHER in pair:
        items.append((r"\draw[attackline,black] (0,0) -- (1.4,0) coordinate (m-end); \coordinate (m) at (m-end);",
                      "undercut", ""))
    t.append(rf"\begin{{scope}}[yshift={bottom - 1.6:.2f}cm,font=\large]")
    t.append(r"\coordinate (prev) at (-15.2,0);")
    for i, (mark, text, colour) in enumerate(items):
        gap = "0" if i == 0 else "1.2cm"
        t.append(rf"\begin{{scope}}[shift={{([xshift={gap}]prev)}}] {mark} \end{{scope}}")
        if "anchor=west] (m)" in mark:
            t.append(rf"\node[anchor=west,{colour}] (lab{i}) at (m.east) {{{text}}};")
        else:
            t.append(rf"\node[anchor=west,{colour}] (lab{i}) at (m) {{{text}}};")
        t.append(rf"\coordinate (prev) at (lab{i}.east);")
    t.append(r"\end{scope}")
    t.append("\\end{tikzpicture}\n\\end{document}\n")
    return "\n".join(t)


def main(only=()):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix="accrual-rules-v3-") as directory:
        work = Path(directory)
        for row, pair in ROWS.items():
            name = f"{row:02d}-{SLUG[pair[0]]}-x-{SLUG[pair[1]]}"
            rows.append({"row": row, "figure": f"{name}.png", "c_1": TITLE[pair[0]],
                         "c_2": TITLE[pair[1]], "tier": tier(pair)})
            if only and row not in only:
                continue
            source = work / f"{name}.tex"
            source.write_text(figure(pair), encoding="utf-8")
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", source.name],
                cwd=work, capture_output=True, text=True,
            )
            if result.returncode:
                raise RuntimeError(f"Could not render {name}:\n{result.stdout[-4000:]}")
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "200",
                            str(work / f"{name}.pdf"), str(OUTPUT / name)], check=True)
            print(OUTPUT / f"{name}.png")
    with (OUTPUT / "manifest.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main({int(a) for a in sys.argv[1:]})
