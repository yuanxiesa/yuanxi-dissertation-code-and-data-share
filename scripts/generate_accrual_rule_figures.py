"""Render one rules-of-accrual figure per observed combination of keyword categories.

Rules (Chapter 7, v5 undercut model):
  r_4(y,x,c,w):  CitationScopedTo(y,x,c,w) => Use(y,w)
  r_5(y,x,c,w):  Cite(y,x,c) AND IsPartOf(w,x) => Use(y,w)
  u_4(y,x,c,w):  CitationScopedToOther(y,x,c,w) => not r_5(y,x,c,w)
  r_3(y,w):      Use(y,w) AND U(w) => UP(w,y)

Each category present in a publication is drawn as a single occurrence c_i with its own
r_5 instance; repeated occurrences of a category add nothing. Output: output/accrual-rules-v1/.
"""
import csv
import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = ROOT / "results" / "chpt7-accrual-keyword-to-visual-patterns.json"
OUTPUT = ROOT / "output" / "accrual-rules-v1"

OTHER = "Scoped to other steps"
AFFECTED = "Scoped to an affected step"
PROTOCOL = "Protocol-level citation"
NOHIT = "Default inference"
ORDER = (AFFECTED, OTHER, PROTOCOL, NOHIT)
SLUG = {AFFECTED: "affected", OTHER: "other", PROTOCOL: "protocol", NOHIT: "no-hit"}
TITLE = {AFFECTED: "affected step", OTHER: "other components", PROTOCOL: "protocol level",
         NOHIT: "no keyword hit"}

PREAMBLE = r"""\documentclass[border=14pt]{standalone}
\usepackage{amsmath,newtxtext,newtxmath,tikz}
\usetikzlibrary{arrows.meta,calc}
\definecolor{supportgreen}{HTML}{17634F}
\definecolor{attackred}{HTML}{B71919}
\definecolor{outgrey}{HTML}{9A9A9A}
\tikzset{
  claim/.style={draw=black,line width=1.2pt,rounded corners=9pt,fill=white,
    minimum width=3.0cm,minimum height=1.25cm,align=center,inner xsep=11pt},
  support/.style={claim,draw=supportgreen,fill=supportgreen!8},
  attack/.style={claim,draw=attackred,fill=attackred!8},
  justified/.style={line width=2.2pt},
  defeated/.style={draw=outgrey,text=outgrey,fill=white,dash pattern=on 5pt off 3pt},
  silent/.style={claim,draw=outgrey,dash pattern=on 1.5pt off 2.5pt},
  inference/.style={-{Stealth[length=9pt,width=9pt]},line width=.65pt,
    double=white,double distance=1.5pt},
  attackline/.style={line width=1.5pt,-{Bar[width=15pt]}},
  rel/.style={font=\itshape\large},
  conj/.style={draw,circle,line width=1pt,fill=white,inner sep=3.5pt},
  occ/.style={font=\LARGE,inner sep=4pt,anchor=south west},
  note/.style={font=\large\itshape,text=outgrey,align=center},
}
\begin{document}
\begin{tikzpicture}[font=\Large]
"""


def tier(present):
    """Risk tier for UP(w,y) under the occurrence-level undercut model."""
    if AFFECTED in present:
        return "High"
    if present == {OTHER}:
        return "Negligible"
    return "Medium"


def tier_v1(present):
    """Tier under notes/accrual-rules-v1.md, for comparison."""
    if present == {OTHER}:
        return "Negligible"
    if AFFECTED in present and OTHER not in present:
        return "High"
    return "Medium"


LANE_ORDER = (OTHER, AFFECTED, PROTOCOL, NOHIT)  # the undercut lane goes on top


def lane_label(category, c):
    text = {
        OTHER: "scoped to other components",
        AFFECTED: r"scoped to $w$",
        PROTOCOL: rf"protocol level: $\mathrm{{CitationScopedTo}}(y,x,{c},x)$",
        NOHIT: "no keyword hit",
    }[category]
    return rf"${c}$\enspace{{\large {text}}}"


def gloss(present, occurrence):
    if AFFECTED in present:
        reason = (rf"$r_4$ supports $\mathrm{{Use}}(y,w)$ from ${occurrence[AFFECTED]}$, "
                  r"the citation scoped to $w$")
        if OTHER in present:
            reason += rf"; the undercut of $r_5(y,x,{occurrence[OTHER]},w)$ does not affect it"
    elif present == {OTHER}:
        reason = r"every occurrence is scoped to other components, so every $r_5$ instance is undercut"
    elif OTHER in present:
        reason = (rf"the undercut removes only $r_5(y,x,{occurrence[OTHER]},w)$; "
                  r"the other occurrences' $r_5$ instances still support $\mathrm{Use}(y,w)$")
    else:
        reason = r"$\mathrm{Use}(y,w)$ rests on $r_5$ alone"
    return reason


def figure(present, count):
    present = set(present)
    lanes = [p for p in LANE_ORDER if p in present]
    # subscripts only when several occurrences must be told apart
    occurrence = ({lanes[0]: "c"} if len(lanes) == 1
                  else {p: f"c_{i}" for i, p in enumerate(lanes, start=1)})
    level = tier(present)
    use_ok = level != "Negligible"
    use_style = "justified" if use_ok else "defeated"
    up_style = "justified,draw=attackred" if use_ok else "defeated"
    heading = " + ".join(TITLE[p] for p in ORDER if p in present)
    pubs = "publication" if count == 1 else "publications"

    t = [PREAMBLE]
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] (tier) at (-15.4,3.6) {{{level}}};")
    t.append(rf"\node[font=\Large,anchor=west] at ([xshift=14pt]tier.east) "
             rf"{{{heading} \quad ({count} {pubs})}};")
    t.append(rf"\node[font=\large,anchor=west] at (-15.4,2.7) {{{gloss(present, occurrence)}}};")
    t.append(rf"\node[claim,{use_style}] (use) at (3.0,-2.8) {{$\mathrm{{Use}}(y,w)$}};")
    t.append(r"""\node[claim] (uw) at (9.0,-0.2) {$\mathrm{U}(w)$};
\node[conj] (and) at (9.0,-2.8) {$\land$};""")
    t.append(rf"\node[claim,{up_style}] (up) at (13.2,-2.8) {{$\mathrm{{UP}}(w,y)$}};")
    t.append(r"""\draw[line width=1pt] (use.east) -- (and.west);
\draw[line width=1pt] (uw.south) -- (and.north);""")
    r3 = "" if use_ok else "outgrey"
    t.append(rf"\draw[inference,{r3}] (and.east) -- "
             rf"node[below=5pt{'' if use_ok else ',text=outgrey'}] {{$r_3(y,w)$}} (up.west);")

    # one lane per occurrence: Cite(y,x,c) AND IsPartOf(w,x) --r_5(y,x,c,w)--> Use(y,w)
    targets = ["use.west", "[xshift=-0.6cm]use.south", "[xshift=0.6cm]use.south"]
    bottom = -2.8
    for k, category in enumerate(lanes):
        c = occurrence[category]
        y = -2.8 - 4.6 * k
        bottom = y - 1.8
        undercut = category == OTHER
        style = "defeated" if undercut else ""
        label = ",text=outgrey" if undercut else ""
        t.append(rf"\node[claim] (cite{k}) at (-13.6,{y + 1.15:.2f}) {{$\mathrm{{Cite}}(y,x,{c})$}};")
        t.append(rf"\node[claim] (part{k}) at (-13.6,{y - 1.15:.2f}) {{$\mathrm{{IsPartOf}}(w,x)$}};")
        t.append(rf"\node[conj] (prem{k}) at (-10.3,{y:.2f}) {{$\land$}};")
        t.append(rf"\node[occ] at (cite{k}.north west) {{{lane_label(category, c)}}};")
        t.append(rf"\draw[line width=1pt] (cite{k}.east) -| (prem{k}.north);")
        t.append(rf"\draw[line width=1pt] (part{k}.east) -| (prem{k}.south);")
        path = "--" if k == 0 else "-|"
        pos = "" if k == 0 else "pos=.25,"
        t.append(rf"\draw[inference,{style}] (prem{k}.east) {path} "
                 rf"node[{pos}below=5pt{label}] {{$r_5(y,x,{c},w)$}} ({targets[k]});")
        if undercut:
            t.append(rf"\coordinate (cut) at ($(prem{k}.east)!.42!(use.west)+(0,0.25)$);")
            t.append(rf"\node[attack] (ev) at ($(cut)+(0,3.3)$) "
                     rf"{{$\mathrm{{CitationScopedToOther}}(y,x,{c},w)$}};")
            t.append(r"\draw[attackline,attackred] (ev.south) -- "
                     r"node[right=5pt,rel,text=attackred] {undercuts ($u_4$)} (cut);")
    if AFFECTED in present:
        c = occurrence[AFFECTED]
        t.append(rf"\node[support,justified] (aff) at (3.0,0.5) "
                 rf"{{$\mathrm{{CitationScopedTo}}(y,x,{c},w)$}};")
        t.append(rf"\node[occ] at (aff.north west) {{${c}$}};")
        t.append(rf"\draw[inference,supportgreen] (aff.south) -- "
                 rf"node[right=5pt,text=supportgreen] {{$r_4(y,x,{c},w)$}} (use.north);")

    t.append(rf"""\begin{{scope}}[yshift={bottom - 1.6:.2f}cm,font=\large]
\node[claim,justified,minimum width=1.6cm,minimum height=.8cm] (l1) at (-14.4,0) {{}};
\node[anchor=west] at (l1.east) {{justified}};
\node[claim,defeated,minimum width=1.6cm,minimum height=.8cm] (l3) at (-8.6,0) {{}};
\node[anchor=west,text=outgrey] at (l3.east) {{defeated or unsupported}};
\draw[inference] (-0.6,0) -- (0.8,0);
\node[anchor=west] at (0.9,0) {{defeasible inference}};
\draw[attackline,black] (6.6,0) -- (8.0,0);
\node[anchor=west] at (8.1,0) {{undercut}};
\end{{scope}}
\end{{tikzpicture}}
\end{{document}}
""")
    return "\n".join(t)


def combinations():
    data = json.loads(PATTERNS.read_text(encoding="utf-8"))
    counts = Counter()
    for pattern in data["patterns"]:
        present = frozenset(k for k, v in pattern["counts"].items() if v)
        counts[present] += pattern["publication_count"]
    return sorted(counts.items(), key=lambda item: (-item[1], [p in item[0] for p in ORDER]))


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix="accrual-rules-v1-") as directory:
        work = Path(directory)
        for index, (present, count) in enumerate(combinations(), start=1):
            name = f"{index:02d}-" + "+".join(SLUG[p] for p in ORDER if p in present)
            source = work / f"{name}.tex"
            source.write_text(figure(present, count), encoding="utf-8")
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", source.name],
                cwd=work, capture_output=True, text=True,
            )
            if result.returncode:
                raise RuntimeError(f"Could not render {name}:\n{result.stdout[-4000:]}")
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "200",
                            str(work / f"{name}.pdf"), str(OUTPUT / name)], check=True)
            rows.append({"figure": f"{name}.png", "categories": " + ".join(
                TITLE[p] for p in ORDER if p in present), "publications": count,
                "tier": tier(set(present)), "tier_v1": tier_v1(set(present))})
            print(OUTPUT / f"{name}.png")
    with (OUTPUT / "manifest.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
