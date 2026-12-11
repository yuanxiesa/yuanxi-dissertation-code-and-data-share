"""Render rules-of-accrual v2: pairwise interactions between occurrence types, derived from the rules.

v1 (generate_accrual_rule_figures.py) drew the keyword combinations observed in the 70
publications. v2 instead asks how two citation occurrences of different kinds interact under
the rules, independently of how often each combination occurs:

  r_4(y,x,c,w):  CitationScopedTo(y,x,c,w) => Use(y,w)
  r_5(y,x,c,w):  Cite(y,x,c) AND IsPartOf(w,x) => Use(y,w)
  u_4(y,x,c,w):  CitationScopedToOther(y,x,c,w) => not r_5(y,x,c,w)
  r_3(y,w):      Use(y,w) AND U(w) => UP(w,y)

No rule takes premises from two occurrences, so any case with more occurrences reduces to
these pairs. Pairs of the same supporting type (affected, protocol level, no match) add nothing
and are not drawn. Output: output/accrual-rules-v2/.
"""
import csv
import sys
import subprocess
import tempfile
from pathlib import Path

from generate_accrual_rule_figures import AFFECTED, NOHIT, OTHER, PREAMBLE, PROTOCOL, ROOT

OUTPUT = ROOT / "output" / "accrual-rules-v2"
NAME = {AFFECTED: "affected step", OTHER: "other components", PROTOCOL: "protocol level",
        NOHIT: "no keyword match"}
TITLE = {AFFECTED: "Affected Components", OTHER: "Other Steps", PROTOCOL: "Protocol Level",
         NOHIT: "No Keyword Match"}
SLUG = {AFFECTED: "affected", OTHER: "other", PROTOCOL: "protocol", NOHIT: "no-match"}

# (occurrence c_1, occurrence c_2, kind of interaction, how it resolves)
PAIRS = [
    (OTHER, AFFECTED, "no conflict",
     r"$u_4$ undercuts only $r_5(y,x,c_1,w)$; nothing attacks $r_4(y,x,c_2,w)$"),
    (PROTOCOL, AFFECTED, "no accrual",
     r"both occurrences support $\mathrm{Use}(y,w)$; the support does not add up, and $r_4$ alone suffices"),
    (NOHIT, AFFECTED, "no accrual",
     r"both occurrences support $\mathrm{Use}(y,w)$; the support does not add up, and $r_4$ alone suffices"),
    (OTHER, PROTOCOL, "partial undercut",
     r"$u_4$ undercuts only $r_5(y,x,c_1,w)$; $r_5(y,x,c_2,w)$ from the protocol-level citation stands"),
    (OTHER, NOHIT, "partial undercut",
     r"$u_4$ undercuts only $r_5(y,x,c_1,w)$; $r_5(y,x,c_2,w)$ from the citation with no match stands"),
    (PROTOCOL, NOHIT, "no accrual",
     r"two unattacked $r_5$ instances; neither strengthens the other"),
    (OTHER, OTHER, "complete undercut",
     r"each occurrence undercuts its own $r_5$ instance; no argument for $\mathrm{Use}(y,w)$ remains"),
]


def tier(pair):
    if AFFECTED in pair:
        return "High"
    if all(p == OTHER for p in pair):
        return "Negligible"
    return "Medium"


def lane_label(category, c):
    text = {
        OTHER: "scoped to other components",
        AFFECTED: r"scoped to $w$",
        PROTOCOL: rf"protocol level: $\mathrm{{CitationScopedTo}}(y,x,{c},x)$",
        NOHIT: "no keyword match",
    }[category]
    return rf"${c}$\enspace{{\large {text}}}"


def figure(pair, kind, resolution):
    level = tier(pair)
    use_ok = level != "Negligible"
    use_style = "justified" if use_ok else "defeated"
    up_style = "justified" if use_ok else "defeated"
    title = rf"{TITLE[pair[0]]} $\times$ {TITLE[pair[1]]}"

    # Defeated elements are drawn in red (dashed) rather than grey.
    t = [PREAMBLE.replace("draw=outgrey,text=outgrey", "draw=attackred,text=attackred", 1)]
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] (title) at (-15.4,3.6) {{{title}}};")
    t.append(rf"\node[claim,{use_style}] (use) at (3.0,-2.8) {{$\mathrm{{Use}}(y,w)$}};")
    t.append(r"""\node[claim] (uw) at (9.0,0.75) {$\mathrm{U}(w)$};
\node[conj] (and) at (9.0,-2.8) {$\land$};""")
    t.append(rf"\node[claim,{up_style}] (up) at (13.2,-2.8) {{$\mathrm{{UP}}(w,y)$}};")
    t.append(r"""\draw[line width=1pt] (use.east) -- (and.west);
\draw[line width=1pt] (uw.south) -- (and.north);""")
    t.append(rf"\draw[inference{'' if use_ok else ',attackred'}] (and.east) -- "
             rf"node[below=5pt{'' if use_ok else ',text=attackred'}] {{$r_3(y,w)$}} (up.west);")

    targets = ["use.west", "[xshift=-0.6cm]use.south"]
    bottom = -2.8
    for k, category in enumerate(pair):
        c = f"c_{k + 1}"
        y = -2.8 - 4.6 * k
        bottom = y - 1.8
        undercut = category == OTHER
        style = "defeated" if undercut else ""
        label = ",text=attackred" if undercut else ""
        t.append(rf"\node[claim] (cite{k}) at (-13.6,{y + 1.15:.2f}) {{$\mathrm{{Cite}}(y,x,{c})$}};")
        t.append(rf"\node[claim] (part{k}) at (-13.6,{y - 1.15:.2f}) {{$\mathrm{{IsPartOf}}(w,x)$}};")
        t.append(rf"\node[conj] (prem{k}) at (-10.3,{y:.2f}) {{$\land$}};")
        t.append(rf"\draw[line width=1pt] (cite{k}.east) -| (prem{k}.north);")
        t.append(rf"\draw[line width=1pt] (part{k}.east) -| (prem{k}.south);")
        path = "--" if k == 0 else "-|"
        pos = "" if k == 0 else "pos=.25,"
        t.append(rf"\draw[inference,{style}] (prem{k}.east) {path} "
                 rf"node[{pos}below=5pt{label}] {{$r_5(y,x,{c},w)$}} ({targets[k]});")
        if undercut:
            rise = 3.3 if k == 0 else 2.2
            t.append(rf"\coordinate (cut{k}) at ($(prem{k}.east)!.42!(prem{k}.east -| use.west)+(0,0.25)$);")
            t.append(rf"\node[attack] (ev{k}) at ($(cut{k})+(0,{rise})$) "
                     rf"{{$\mathrm{{CitationScopedToOther}}(y,x,{c},w)$}};")
            t.append(rf"\draw[attackline,attackred] (ev{k}.south) -- "
                     rf"node[right=5pt,rel,text=attackred] {{undercuts ($u_4$)}} (cut{k});")
        if category == AFFECTED:
            t.append(rf"\node[support,justified] (aff) at (3.0,0.75) "  # level with the top-lane undercutter
                     rf"{{$\mathrm{{CitationScopedTo}}(y,x,{c},w)$}};")
            t.append(rf"\draw[inference,supportgreen] (aff.south) -- "
                     rf"node[right=5pt,text=supportgreen] {{$r_4(y,x,{c},w)$}} (use.north);")

    t.append(rf"""\begin{{scope}}[yshift={bottom - 1.6:.2f}cm,font=\large]
\node[claim,justified,minimum width=1.6cm,minimum height=.8cm] (l1) at (-14.4,0) {{}};
\node[anchor=west] (t1) at (l1.east) {{justified}};
\node[claim,defeated,minimum width=1.6cm,minimum height=.8cm,anchor=west] (l3) at ([xshift=1.2cm]t1.east) {{}};
\node[anchor=west,text=attackred] (t3) at (l3.east) {{defeated}};
\draw[inference] ([xshift=1.2cm]t3.east) -- ++(1.4,0) coordinate (a1);
\node[anchor=west] (t4) at (a1) {{defeasible inference}};
\draw[attackline,black] ([xshift=1.2cm]t4.east) -- ++(1.4,0) coordinate (a2);
\node[anchor=west] at (a2) {{undercut}};
\end{{scope}}
\end{{tikzpicture}}
\end{{document}}
""")
    return "\n".join(t)


def main(only=()):
    """Render every pair, or only the figure numbers in `only` (e.g. 1 3)."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix="accrual-rules-v2-") as directory:
        work = Path(directory)
        for index, (first, second, kind, resolution) in enumerate(PAIRS, start=1):
            pair = (first, second)
            name = f"{index:02d}-{SLUG[first]}-x-{SLUG[second]}"
            rows.append({"figure": f"{name}.png", "c_1": NAME[first], "c_2": NAME[second],
                         "interaction": kind, "tier": tier(pair)})
            if only and index not in only:
                continue
            source = work / f"{name}.tex"
            source.write_text(figure(pair, kind, resolution), encoding="utf-8")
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
