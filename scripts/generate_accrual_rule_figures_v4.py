"""Render rules-of-accrual v4: the ten pairwise cases, with risk read off the status of Use(y,w).

v4 adds an argument against use, so that Medium is a formal state (unresolved) rather than
an unstated classification:

  r_4(y,x,c,w):  CitationScopedTo(y,x,c,w)       => Use(y,w)
  r_5(y,x,c,w):  Cite(y,x,c) AND IsPartOf(w,x)    => Use(y,w)
  r_6(y,x,c,w):  Cite(y,x,c) AND IsPartOf(w,x)    => not Use(y,w)     (new in v4)
  u_4(y,x,c,w):  CitationScopedToOther(y,x,c,w)   => not r_5(y,x,c,w)
  r_3(y,w):      Use(y,w) AND U(w)                => UP(w,y)
  Preference:    r_4 > r_6; r_5 and r_6 unranked.

Grounded status of Use(y,w):
  High        justified   some occurrence scoped to w; r_4 defeats every r_6
  Medium      unresolved  r_5 and r_6 rebut each other and nothing breaks the tie
  Negligible  defeated    u_4 removes every r_5; the r_6 arguments stand

Rows follow Table tab:pairwise-interactions (1-10); c_1 is the occurrence named first.
Row 1 (Affected x Affected) draws only the r_4 arguments (user decision, 2026-12-10).
Colour = argument status: black justified, amber unresolved, dashed red defeated.

Usage: python3 generate_accrual_rule_figures_v4.py [row ...]   (no rows = all; 0 = full schema)
Output: output/accrual-rules-v4/.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

from generate_accrual_rule_figures import AFFECTED, NOHIT, OTHER, PREAMBLE, PROTOCOL, ROOT

OUTPUT = ROOT / "output" / "accrual-rules-v4"
TITLE = {AFFECTED: "Affected Component", OTHER: "Other Steps", PROTOCOL: "Protocol Level",
         NOHIT: "No Keyword Match"}
SLUG = {AFFECTED: "affected", OTHER: "other", PROTOCOL: "protocol", NOHIT: "no-match"}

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

TOP = 0.75               # top row: lane-1 undercutter, scope boxes, U(w)
LANE = [-2.8, -7.4]      # occurrence lanes; lane 1 is level with Use(y,w)
NEG = (-1.5, -5.1)       # not Use(y,w), between the lanes
PRE = PREAMBLE.replace("draw=outgrey,text=outgrey", "draw=attackred,text=attackred", 1).replace(
    r"\tikzset{",
    r"""\definecolor{undecamber}{HTML}{B86E00}
\tikzset{
  undec/.style={draw=undecamber,text=undecamber,line width=2.2pt,dash pattern=on 1.5pt off 2.5pt},
  rebut/.style={line width=1.5pt,{Stealth[length=10pt,width=9pt]}-{Stealth[length=10pt,width=9pt]}},
  rebutone/.style={line width=1.5pt,-{Stealth[length=10pt,width=9pt]}},
  defline/.style={draw=attackred,text=attackred,dash pattern=on 5pt off 3pt},""", 1)


def tier(pair):
    if AFFECTED in pair:
        return "High"
    if all(p == OTHER for p in pair):
        return "Negligible"
    return "Medium"


def figure(pair):
    level = tier(pair)
    # status of Use(y,w), not Use(y,w), and of the standing r_5 / r_6 arguments
    use, neg, r5, r6, up = {
        "High": ("justified", "defeated", "", ",defline", "justified"),
        "Medium": ("undec", "undec", ",undecamber", ",undecamber", "undec"),
        "Negligible": ("defeated", "justified", "", "", "defeated"),
    }[level]
    text = {"": "", ",defline": ",text=attackred", ",undecamber": ",text=undecamber"}
    r3 = {"High": "", "Medium": ",undecamber", "Negligible": ",attackred"}[level]
    title = rf"{TITLE[pair[0]]} $\times$ {TITLE[pair[1]]}"
    lanes = [] if pair == (AFFECTED, AFFECTED) else list(enumerate(pair))

    t = [PRE]
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] at (-15.4,{TOP + 2.0}) {{{title}}};")
    t.append(rf"\node[claim,{use}] (use) at (3.0,{LANE[0]}) {{$\mathrm{{Use}}(y,w)$}};")
    t.append(rf"\node[claim] (uw) at (9.0,{TOP}) {{$\mathrm{{U}}(w)$}};")
    t.append(rf"\node[conj] (and) at (9.0,{LANE[0]}) {{$\land$}};")
    t.append(rf"\node[claim,{up}] (up) at (13.2,{LANE[0]}) {{$\mathrm{{UP}}(w,y)$}};")
    t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
    t.append(r"\draw[line width=1pt] (uw.south) -- (and.north);")
    t.append(rf"\draw[inference{r3}] (and.east) -- "
             rf"node[below=5pt{r3.replace(',', ',text=')}] "
             rf"{{$r_3(y,w)$}} (up.west);")
    t.append(r"\coordinate (uses) at ([xshift=-0.6cm]use.south);")

    bottom = LANE[0] - 0.9
    if lanes:
        bottom = LANE[1] - 1.8
        t.append(rf"\node[claim,{neg}] (neg) at {NEG} {{$\neg\mathrm{{Use}}(y,w)$}};")
        # Rebuttal between Use and not-Use (only when both sides have an argument).
        if level == "High":
            t.append(r"\draw[rebutone] (use.south west) -- (neg.north east);")
        elif level == "Medium":
            t.append(r"\draw[rebut,undecamber] (use.south west) -- node[left=6pt,rel,text=undecamber] {rebut} (neg.north east);")

    for k, category in lanes:
        c = f"c_{k + 1}"
        y = LANE[k]
        undercut = category == OTHER
        t.append(rf"\node[claim] (cite{k}) at (-13.6,{y + 1.15:.2f}) {{$\mathrm{{Cite}}(y,x,{c})$}};")
        t.append(rf"\node[claim] (part{k}) at (-13.6,{y - 1.15:.2f}) {{$\mathrm{{IsPartOf}}(w,x)$}};")
        t.append(rf"\node[conj] (prem{k}) at (-10.3,{y:.2f}) {{$\land$}};")
        t.append(rf"\draw[line width=1pt] (cite{k}.east) -| (prem{k}.north);")
        t.append(rf"\draw[line width=1pt] (part{k}.east) -| (prem{k}.south);")

        # r_5 towards Use(y,w)
        s5 = ",defline" if undercut else r5  # no fill: a filled L-path would hide not-Use
        if k == 0:
            t.append(rf"\draw[inference{s5}] (prem0.east) -- node[pos=.8,above=4pt{text[s5]}] "
                     rf"{{$r_5(y,x,{c},w)$}} (use.west);")
        else:
            t.append(rf"\draw[inference{s5}] (prem1.east) -| node[pos=.25,below=5pt{text[s5]}] "
                     rf"{{$r_5(y,x,{c},w)$}} (uses);")

        # r_6 towards not Use(y,w): leaves the conjunction diagonally, then runs to not-Use
        if k == 0:
            t.append(rf"\draw[inference{r6}] (prem0.-45) -- ++(0.5,-0.5) coordinate (b0) "
                     rf"-- node[pos=.45,below=4pt{text[r6]}] {{$r_6(y,x,{c},w)$}} (b0 -| neg) -- (neg.north);")
        else:
            t.append(rf"\draw[inference{r6}] (prem1.45) -- ++(0.5,0.5) coordinate (b1) "
                     rf"-- node[pos=.45,above=4pt{text[r6]}] {{$r_6(y,x,{c},w)$}} (b1 -| neg) -- (neg.south);")

        if undercut:
            target = "use.west" if k == 0 else "uses"
            frac = ".42" if k == 0 else ".72"
            sign = 1 if k == 0 else -1
            t.append(rf"\coordinate (cut{k}) at ($(prem{k}.east)!{frac}!(prem{k}.east -| {target})"
                     rf"+(0,{0.25 * sign})$);")
            if k == 0:
                t.append(rf"\node[attack] (ev{k}) at (cut{k} |- 0,{TOP}) "
                         rf"{{$\mathrm{{CitationScopedToOther}}(y,x,{c},w)$}};")
                t.append(rf"\draw[attackline,attackred] (ev{k}.south) -- "
                         rf"node[right=5pt,rel,text=attackred] {{undercuts ($u_4$)}} (cut{k});")
            else:
                bottom = y - 3.15
                t.append(rf"\node[attack] (ev{k}) at ($(cut{k})+(0,-2.2)$) "
                         rf"{{$\mathrm{{CitationScopedToOther}}(y,x,{c},w)$}};")
                t.append(rf"\draw[attackline,attackred] (ev{k}.north) -- "
                         rf"node[right=5pt,rel,text=attackred] {{undercuts ($u_4$)}} (cut{k});")

    affected = [k for k, category in enumerate(pair) if category == AFFECTED]
    for k in affected:
        c = f"c_{k + 1}"
        if len(affected) == 2 and k == 0:
            t.append(rf"\node[support,justified] (aff{k}) at (-4.4,{TOP}) "
                     rf"{{$\mathrm{{CitationScopedTo}}(y,x,{c},w)$}};")
            t.append(r"\coordinate (usen) at ([xshift=-0.6cm]use.north);")
            t.append(rf"\draw[inference,supportgreen] (aff{k}.south) |- (usen |- 0,-1.0) -- (usen);")
            t.append(rf"\node[below=4pt,text=supportgreen] at (aff{k}.south |- 0,-1.0) "
                     rf"[xshift=2.6cm] {{$r_4(y,x,{c},w)$}};")
        else:
            shift = "[xshift=0.3cm]" if len(affected) == 2 else ""
            t.append(rf"\node[support,justified] (aff{k}) at (3.0,{TOP}) "
                     rf"{{$\mathrm{{CitationScopedTo}}(y,x,{c},w)$}};")
            t.append(rf"\draw[inference,supportgreen] ({shift}aff{k}.south) -- "
                     rf"node[right=5pt,text=supportgreen] {{$r_4(y,x,{c},w)$}} ({shift}use.north);")

    # Legend: only what this figure uses.
    box = r"\node[claim,{},minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {{}};"
    line = r"\draw[{}] (0,0) -- (1.4,0) coordinate (m);"
    items = [(box.format("justified"), "justified", "", True)]
    if level == "Medium":
        items.append((box.format("undec"), "unresolved", "text=undecamber", True))
    if OTHER in pair or level == "Negligible" or (level == "High" and lanes):
        items.append((box.format("defeated"), "defeated", "text=attackred", True))
    items.append((line.format("inference"), "defeasible inference", "", False))
    if OTHER in pair:
        items.append((line.format("attackline,black"), "undercut", "", False))
    if lanes and level != "Negligible":
        items.append((line.format("rebutone"), r"rebut ($r_4 > r_6$)", "", False) if level == "High"
                     else (line.format("rebut"), "rebut", "", False))
    t.append(rf"\begin{{scope}}[yshift={bottom - 1.6:.2f}cm,font=\large]")
    t.append(r"\coordinate (prev) at (-15.2,0);")
    for i, (mark, label, colour, is_box) in enumerate(items):
        gap = "0" if i == 0 else "1.2cm"
        t.append(rf"\begin{{scope}}[shift={{([xshift={gap}]prev)}}] {mark} \end{{scope}}")
        t.append(rf"\node[anchor=west,{colour}] (lab{i}) at ({'m.east' if is_box else 'm'}) {{{label}}};")
        t.append(rf"\coordinate (prev) at (lab{i}.east);")
    t.append(r"\end{scope}")
    t.append("\\end{tikzpicture}\n\\end{document}\n")
    return "\n".join(t)


def schema():
    """Full schema: every rule once, for one generic occurrence c, with no status applied."""
    y = LANE[0]
    t = [PRE]
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] at (-15.4,{TOP + 2.0}) {{Full Schema for One Citation Occurrence $c$}};")
    t.append(rf"\node[claim] (cite) at (-13.6,{y + 1.15:.2f}) {{$\mathrm{{Cite}}(y,x,c)$}};")
    t.append(rf"\node[claim] (part) at (-13.6,{y - 1.15:.2f}) {{$\mathrm{{IsPartOf}}(w,x)$}};")
    t.append(rf"\node[conj] (prem) at (-10.3,{y}) {{$\land$}};")
    t.append(r"\draw[line width=1pt] (cite.east) -| (prem.north);")
    t.append(r"\draw[line width=1pt] (part.east) -| (prem.south);")
    t.append(rf"\node[claim] (use) at (3.0,{y}) {{$\mathrm{{Use}}(y,w)$}};")
    t.append(rf"\node[claim] (neg) at {NEG} {{$\neg\mathrm{{Use}}(y,w)$}};")
    t.append(rf"\node[claim] (uw) at (9.0,{TOP}) {{$\mathrm{{U}}(w)$}};")
    t.append(rf"\node[conj] (and) at (9.0,{y}) {{$\land$}};")
    t.append(rf"\node[claim] (up) at (13.2,{y}) {{$\mathrm{{UP}}(w,y)$}};")
    t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
    t.append(r"\draw[line width=1pt] (uw.south) -- (and.north);")
    t.append(r"\draw[inference] (and.east) -- node[below=5pt] {$r_3(y,w)$} (up.west);")
    t.append(r"\draw[inference] (prem.east) -- node[pos=.8,above=4pt] {$r_5(y,x,c,w)$} (use.west);")
    t.append(r"\draw[inference] (prem.-45) -- ++(0.5,-0.5) coordinate (b0) -- "
             r"node[pos=.45,below=4pt] {$r_6(y,x,c,w)$} (b0 -| neg) -- (neg.north);")
    t.append(rf"\node[support] (aff) at (3.0,{TOP}) {{$\mathrm{{CitationScopedTo}}(y,x,c,w)$}};")
    t.append(r"\draw[inference,supportgreen] (aff.south) -- node[right=5pt,text=supportgreen] "
             r"{$r_4(y,x,c,w)$} (use.north);")
    t.append(r"\coordinate (cut) at ($(prem.east)!.42!(use.west)+(0,0.25)$);")
    t.append(rf"\node[attack] (ev) at (cut |- 0,{TOP}) {{$\mathrm{{CitationScopedToOther}}(y,x,c,w)$}};")
    t.append(r"\draw[attackline,attackred] (ev.south) -- node[right=5pt,rel,text=attackred] "
             r"{undercuts ($u_4$)} (cut);")
    t.append(r"\draw[rebut] (use.south west) -- (neg.north east);")
    bottom = NEG[1] - 0.8
    t.append(rf"""\begin{{scope}}[yshift={bottom - 1.6:.2f}cm,font=\large]
\draw[inference] (-15.2,0) -- (-13.8,0) node[anchor=west,black] {{defeasible inference}};
\draw[attackline,black] (-7.6,0) -- (-6.2,0) node[anchor=west] {{undercut}};
\draw[rebut] (-2.4,0) -- (-1.0,0) node[anchor=west] {{rebut; preference $r_4 > r_6$, $r_5$ and $r_6$ unranked}};
\end{{scope}}""")
    t.append("\\end{tikzpicture}\n\\end{document}\n")
    return "\n".join(t)


def render(name, source_text, work):
    source = work / f"{name}.tex"
    source.write_text(source_text, encoding="utf-8")
    result = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", source.name],
                            cwd=work, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"Could not render {name}:\n{result.stdout[-4000:]}")
    subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "200",
                    str(work / f"{name}.pdf"), str(OUTPUT / name)], check=True)
    print(OUTPUT / f"{name}.png")


def main(only=()):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix="accrual-rules-v4-") as directory:
        work = Path(directory)
        if not only or 0 in only:
            render("00-schema", schema(), work)
        for row, pair in ROWS.items():
            name = f"{row:02d}-{SLUG[pair[0]]}-x-{SLUG[pair[1]]}"
            status = {"High": "justified", "Medium": "unresolved", "Negligible": "defeated"}[tier(pair)]
            rows.append({"row": row, "figure": f"{name}.png", "c_1": TITLE[pair[0]],
                         "c_2": TITLE[pair[1]], "use_status": status, "tier": tier(pair)})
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
