"""Render defeasible reasoning schema v7: one citation occurrence, with argument status.

For Chapter 7 publications that do not need accrual (one citation context, at most one
keyword match). The rules are those of the pairwise accrual figures (v4/v5):

  r_4(y,x,c,w):  CitationScopedTo(y,x,c,w)       => Use(y,w)
  r_5(y,x,c,w):  Cite(y,x,c) AND IsPartOf(w,x)    => Use(y,w)
  r_6(y,x,c,w):  Cite(y,x,c) AND IsPartOf(w,x)    => not Use(y,w)
  u_4(y,x,c,w):  CitationScopedToOther(y,x,c,w)   => not r_5(y,x,c,w)
  r_3(y,w):      Use(y,w) AND U(w)                => UP(w,y)
  Preference:    r_4 > r_6; r_5 and r_6 unranked.

Three cases (a protocol-level keyword is a plain Cite(y,x,c), so it is No Keyword Match):
  Affected Component  UP(w,y) justified   High risk
  Other Steps         UP(w,y) defeated    Negligible risk
  No Keyword Match    UP(w,y) unresolved  Medium risk

Colour = argument status: black justified, dotted amber unresolved, dashed red defeated.

Chapter 6 (publication level, Cite(y,x)): awareness, introduction-only and review, each
showing the undercut inference and everything after it as defeated (dashed red).
citation-to-propagation and citation-use-propagation stay as in v6.

Usage: python3 generate_reasoning_diagrams_v7.py [--chapter 6|7|all]
Output: output/defeasible-reasoning-v7/chapter-6/, chapter-7/ (schema figures) and
keyword-cards/ (affected-component, other-steps, no-keyword-match, used by the non-accrual cards).
"""
import subprocess
import tempfile
from pathlib import Path

import generate_accrual_rule_figures_v4 as v4
from generate_accrual_rule_figures import AFFECTED, NOHIT, OTHER, ROOT

OUTPUT = ROOT / "output" / "defeasible-reasoning-v7" / "chapter-7"
OUTPUT_CARDS = OUTPUT.with_name("keyword-cards")  # figures for the non-accrual cards
CASES = {
    "affected-component": AFFECTED,
    "other-steps": OTHER,
    "no-keyword-match": NOHIT,
}
LEVEL = {AFFECTED: "High", OTHER: "Negligible", NOHIT: "Medium"}
STATUS = {"High": "justified", "Medium": "unresolved", "Negligible": "defeated"}
RISK = {"High": "High Risk", "Medium": "Medium Risk", "Negligible": "Negligible Risk"}


def figure(category):
    level = LEVEL[category]
    use, neg, r5, r6, up = {
        "High": ("justified", "defeated", "", ",defline", "justified"),
        "Medium": ("undec", "undec", ",undecamber", ",undecamber", "undec"),
        "Negligible": ("defeated", "justified", ",defline", "", "defeated"),
    }[level]
    text = {"": "", ",defline": ",text=attackred", ",undecamber": ",text=undecamber"}
    r3 = {"High": "", "Medium": ",undecamber", "Negligible": ",attackred"}[level]
    y, top = v4.LANE[0], v4.TOP

    t = [v4.PRE]
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] at (-15.4,{top + 2.0}) {{{v4.TITLE[category]}}};")
    t.append(rf"\node[font=\Large,anchor=west] at (-15.4,{top + 1.1:.2f}) "
             rf"{{$\mathrm{{UP}}(w,y)$ {STATUS[level]}, at {RISK[level]}}};")
    t.append(rf"\node[claim] (cite) at (-13.6,{y + 1.15:.2f}) {{$\mathrm{{Cite}}(y,x,c)$}};")
    t.append(rf"\node[claim] (part) at (-13.6,{y - 1.15:.2f}) {{$\mathrm{{IsPartOf}}(w,x)$}};")
    t.append(rf"\node[conj] (prem) at (-10.3,{y}) {{$\land$}};")
    t.append(r"\draw[line width=1pt] (cite.east) -| (prem.north);")
    t.append(r"\draw[line width=1pt] (part.east) -| (prem.south);")
    t.append(rf"\node[claim,{use}] (use) at (3.0,{y}) {{$\mathrm{{Use}}(y,w)$}};")
    t.append(rf"\node[claim,{neg}] (neg) at {v4.NEG} {{$\neg\mathrm{{Use}}(y,w)$}};")
    t.append(rf"\node[claim] (uw) at (9.0,{top}) {{$\mathrm{{U}}(w)$}};")
    t.append(rf"\node[conj] (and) at (9.0,{y}) {{$\land$}};")
    t.append(rf"\node[claim,{up}] (up) at (13.2,{y}) {{$\mathrm{{UP}}(w,y)$}};")
    t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
    t.append(r"\draw[line width=1pt] (uw.south) -- (and.north);")
    t.append(rf"\draw[inference{r3}] (and.east) -- node[below=5pt{r3.replace(',', ',text=')}] "
             rf"{{$r_3(y,w)$}} (up.west);")

    t.append(rf"\draw[inference{r5}] (prem.east) -- node[pos=.8,above=4pt{text[r5]}] "
             rf"{{$r_5(y,x,c,w)$}} (use.west);")
    t.append(rf"\draw[inference{r6}] (prem.-45) -- ++(0.5,-0.5) coordinate (b0) "
             rf"-- node[pos=.45,below=4pt{text[r6]}] {{$r_6(y,x,c,w)$}} (b0 -| neg) -- (neg.north);")

    if level == "High":
        t.append(rf"\node[support,justified] (aff) at (3.0,{top}) "
                 rf"{{$\mathrm{{CitationScopedTo}}(y,x,c,w)$}};")
        t.append(r"\draw[inference,supportgreen] (aff.south) -- "
                 r"node[right=5pt,text=supportgreen] {$r_4(y,x,c,w)$} (use.north);")
        t.append(r"\draw[rebutone] (use.south west) -- (neg.north east);")
    elif level == "Medium":
        t.append(r"\draw[rebut,undecamber] (use.south west) -- "
                 r"node[left=6pt,rel,text=undecamber] {rebut} (neg.north east);")
    else:
        t.append(r"\coordinate (cut) at ($(prem.east)!.42!(use.west)+(0,0.25)$);")
        t.append(rf"\node[attack] (ev) at (cut |- 0,{top}) "
                 rf"{{$\mathrm{{CitationScopedToOther}}(y,x,c,w)$}};")
        t.append(r"\draw[attackline,attackred] (ev.south) -- "
                 r"node[right=5pt,rel,text=attackred] {undercuts ($u_4$)} (cut);")

    box = r"\node[claim,{},minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {{}};"
    line = r"\draw[{}] (0,0) -- (1.4,0) coordinate (m);"
    items = [(box.format("justified"), "justified", "", True)]
    if level == "Medium":
        items.append((box.format("undec"), "unresolved", "text=undecamber", True))
    else:
        items.append((box.format("defeated"), "defeated", "text=attackred", True))
    items.append((line.format("inference"), "defeasible inference", "", False))
    if level == "Negligible":
        items.append((line.format("attackline,black"), "undercut", "", False))
    elif level == "High":
        items.append((line.format("rebutone"), r"rebut ($r_4 > r_6$)", "", False))
    else:
        items.append((line.format("rebut"), "rebut", "", False))
    bottom = v4.NEG[1] - 0.8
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


# Chapter 6 (publication level, Cite(y,x)): the three undercut schemas with status.
# citation-to-propagation and citation-use-propagation are unchanged from v6.
OUTPUT_CH6 = OUTPUT.with_name("chapter-6")
CH6 = {
    # name: (title, undercutter, undercut label, undercut rule)
    "awareness": ("Awareness", r"\mathrm{AwareOfProblem}(y,x)", r"u_1(y,x)", "r1"),
    "introduction-only": ("Introduction Only", r"\mathrm{IntroOnly}(y,x)", r"u_3(y,x)", "r2"),
    "review": ("Review", r"\mathrm{Review}(y)", r"u_2(y,x)", "r2"),
}
# Chapter 7, occurrence level: background citation (same shape as review, with c).
CH7_UNDERCUT = {
    "background-citation": ("Background Citation", r"\mathrm{BackgroundCitation}(y,x,c)",
                            r"u_5(y,x,c)", "r2"),
}
CH6_TOP = 3.14


def figure_ch6(name, spec=None, chapter7=False):
    title, defeater, label, rule = spec or CH6[name]
    cite, r2 = (r"\mathrm{Cite}(y,x,c)", "r_2(y,x,c)") if chapter7 else (r"\mathrm{Cite}(y,x)", "r_2(y,x)")
    status = r"$\mathrm{UP}(x,y)$ defeated" + (", at Negligible Risk" if chapter7 else "")
    top = CH6_TOP
    t = [v4.PRE]
    if rule == "r1":
        left = 0.0
        t.append(r"\node[claim,anchor=west] (prem) at (0,0) {$\mathrm{Cite}(y,x)\land\mathrm{U}(x)$};")
        t.append(r"\node[claim,defeated] (up) at (11.0,0) {$\mathrm{UP}(x,y)$};")
        t.append(r"\draw[inference,defline] (prem.east) -- node[below=5pt,text=attackred] "
                 r"{$r_1(y,x)$} (up.west);")
        t.append(r"\coordinate (cut) at ($(prem.east)!.5!(up.west)+(0,0.25)$);")
    else:
        left = -3.15
        t.append(rf"\node[claim] (cite) at (-1.6,0) {{${cite}$}};")
        t.append(r"\node[claim,defeated] (use) at (5,0) {$\mathrm{Use}(y,x)$};")
        t.append(r"\node[conj] (and) at (8.35,0) {$\land$};")
        t.append(rf"\node[claim] (ux) at (8.35,{top}) {{$\mathrm{{U}}(x)$}};")
        t.append(r"\node[claim,defeated] (up) at (12.3,0) {$\mathrm{UP}(x,y)$};")
        t.append(r"\draw[inference,defline] (cite.east) -- node[below=5pt,text=attackred] "
                 rf"{{${r2}$}} (use.west);")
        t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
        t.append(r"\draw[line width=1pt] (ux.south) -- (and.north);")
        t.append(r"\draw[inference,attackred] (and.east) -- node[below=5pt,text=attackred] "
                 r"{$r_3(y,x)$} (up.west);")
        t.append(r"\coordinate (cut) at ($(cite.east)!.5!(use.west)+(0,0.25)$);")
    t.append(rf"\node[attack] (ev) at (cut |- 0,{top}) {{${defeater}$}};")
    t.append(rf"\draw[attackline,attackred] (ev.south) -- "
             rf"node[right=5pt,rel,text=attackred] {{undercuts (${label}$)}} (cut);")
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] at ({left},{top + 2.0}) {{{title}}};")
    t.append(rf"\node[font=\Large,anchor=west] at ({left},{top + 1.1:.2f}) "
             rf"{{{status}}};")

    box = r"\node[claim,defeated,minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {};"
    items = [(box, "defeated", "text=attackred", True),
             (r"\draw[inference] (0,0) -- (1.4,0) coordinate (m);", "defeasible inference", "", False),
             (r"\draw[attackline,black] (0,0) -- (1.4,0) coordinate (m);", "undercut", "", False)]
    t.append(r"\begin{scope}[yshift=-2.3cm,font=\large]")
    t.append(rf"\coordinate (prev) at ({left + 0.2},0);")
    for i, (mark, text, colour, is_box) in enumerate(items):
        gap = "0" if i == 0 else "1.2cm"
        t.append(rf"\begin{{scope}}[shift={{([xshift={gap}]prev)}}] {mark} \end{{scope}}")
        t.append(rf"\node[anchor=west,{colour}] (lab{i}) at ({'m.east' if is_box else 'm'}) {{{text}}};")
        t.append(rf"\coordinate (prev) at (lab{i}.east);")
    t.append(r"\end{scope}")
    t.append("\\end{tikzpicture}\n\\end{document}\n")
    return "\n".join(t)


def render(jobs, work):
    for name, tex, output in jobs:
        output.mkdir(parents=True, exist_ok=True)
        source = work / f"{name}.tex"
        source.write_text(tex, encoding="utf-8")
        result = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                                 source.name], cwd=work, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(f"Could not render {name}:\n{result.stdout[-4000:]}")
        subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "200",
                        str(work / f"{name}.pdf"), str(output / name)], check=True)
        print(output / f"{name}.png")


def figure_protocol(v="x", title="Protocol Level"):
    """Scope schema as in v6 (r_4 to Use(y,v)), with status: justified, High.

    v = x: protocol-level citation; v = w: citation scoped to the affected component
    (boltzmann). The protocol-level = no-keyword-match treatment belongs to the accrual
    discussion only.
    """
    top = CH6_TOP
    up_args = f"{v},y"
    t = [v4.PRE]
    t.append(rf"\node[support,justified] (scope) at (0,{top}) {{$\mathrm{{CitationScopedTo}}(y,x,c,{v})$}};")
    t.append(rf"\node[claim,justified] (use) at (0,0) {{$\mathrm{{Use}}(y,{v})$}};")
    t.append(rf"\node[claim] (ux) at (5.6,{top}) {{$\mathrm{{U}}({v})$}};")
    t.append(r"\node[conj] (and) at (5.6,0) {$\land$};")
    t.append(rf"\node[claim,justified] (up) at (10.0,0) {{$\mathrm{{UP}}({up_args})$}};")
    t.append(r"\draw[inference,supportgreen] (scope.south) -- "
             rf"node[right=5pt,text=supportgreen] {{$r_4(y,x,c,{v})$}} (use.north);")
    t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
    t.append(r"\draw[line width=1pt] (ux.south) -- (and.north);")
    t.append(rf"\draw[inference] (and.east) -- node[below=5pt] {{$r_3(y,{v})$}} (up.west);")
    t.append(r"\path (scope.west); \pgfgetlastxy{\lx}{\ly}")
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] (title) at (\lx,{top + 2.0}) {{{title}}};")
    t.append(rf"\node[font=\Large,anchor=west] at (\lx,{top + 1.1:.2f}) "
             rf"{{$\mathrm{{UP}}({up_args})$ justified, at High Risk}};")
    box = r"\node[claim,justified,minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {};"
    items = [(box, "justified", True),
             (r"\draw[inference] (0,0) -- (1.4,0) coordinate (m);", "defeasible inference", False)]
    t.append(r"\begin{scope}[yshift=-2.3cm,font=\large]")
    t.append(r"\coordinate (prev) at ($(\lx,0)+(0.2,0)$);")
    for i, (mark, text, is_box) in enumerate(items):
        gap = "0" if i == 0 else "1.2cm"
        t.append(rf"\begin{{scope}}[shift={{([xshift={gap}]prev)}}] {mark} \end{{scope}}")
        t.append(rf"\node[anchor=west] (lab{i}) at ({'m.east' if is_box else 'm'}) {{{text}}};")
        t.append(rf"\coordinate (prev) at (lab{i}.east);")
    t.append(r"\end{scope}")
    t.append("\\end{tikzpicture}\n\\end{document}\n")
    return "\n".join(t)


def figure_scoped_other():
    """Citation scoped to other steps as in v6 (r_5 undercut by u_4), with status: defeated."""
    top = CH6_TOP
    t = [v4.PRE]
    t.append(r"\node[claim] (cite) at (-1.6,0.95) {$\mathrm{Cite}(y,x,c)$};")
    t.append(r"\node[claim] (part) at (-1.6,-0.95) {$\mathrm{IsPartOf}(w,x)$};")
    t.append(r"\node[conj] (prem) at (1.6,0) {$\land$};")
    t.append(r"\draw[line width=1pt] (cite.east) -| (prem.north);")
    t.append(r"\draw[line width=1pt] (part.east) -| (prem.south);")
    t.append(r"\node[claim,defeated] (use) at (9.2,0) {$\mathrm{Use}(y,w)$};")
    t.append(r"\node[conj] (and) at (12.6,0) {$\land$};")
    t.append(rf"\node[claim] (uw) at (12.6,{top}) {{$\mathrm{{U}}(w)$}};")
    t.append(r"\node[claim,defeated] (up) at (16.4,0) {$\mathrm{UP}(w,y)$};")
    t.append(r"\draw[inference,defline] (prem.east) -- node[below=5pt,text=attackred] "
             r"{$r_5(y,x,c,w)$} (use.west);")
    t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
    t.append(r"\draw[line width=1pt] (uw.south) -- (and.north);")
    t.append(r"\draw[inference,attackred] (and.east) -- node[below=5pt,text=attackred] "
             r"{$r_3(y,w)$} (up.west);")
    t.append(r"\coordinate (cut) at ($(prem.east)!.5!(use.west)+(0,0.25)$);")
    t.append(rf"\node[attack] (ev) at (cut |- 0,{top}) {{$\mathrm{{CitationScopedToOther}}(y,x,c,w)$}};")
    t.append(r"\draw[attackline,attackred] (ev.south) -- "
             r"node[right=5pt,rel,text=attackred] {undercuts ($u_4(y,x,c,w)$)} (cut);")
    t.append(r"\path (part.west); \pgfgetlastxy{\lx}{\ly}")
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] at (\lx,{top + 2.0}) {{Other Steps}};")
    t.append(rf"\node[font=\Large,anchor=west] at (\lx,{top + 1.1:.2f}) "
             r"{$\mathrm{UP}(w,y)$ defeated, at Negligible Risk};")
    box = r"\node[claim,defeated,minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {};"
    items = [(box, "defeated", "text=attackred", True),
             (r"\draw[inference] (0,0) -- (1.4,0) coordinate (m);", "defeasible inference", "", False),
             (r"\draw[attackline,black] (0,0) -- (1.4,0) coordinate (m);", "undercut", "", False)]
    t.append(r"\begin{scope}[yshift=-2.9cm,font=\large]")
    t.append(r"\coordinate (prev) at ($(\lx,0)+(0.2,0)$);")
    for i, (mark, text, colour, is_box) in enumerate(items):
        gap = "0" if i == 0 else "1.2cm"
        t.append(rf"\begin{{scope}}[shift={{([xshift={gap}]prev)}}] {mark} \end{{scope}}")
        t.append(rf"\node[anchor=west,{colour}] (lab{i}) at ({'m.east' if is_box else 'm'}) {{{text}}};")
        t.append(rf"\coordinate (prev) at (lab{i}.east);")
    t.append(r"\end{scope}")
    t.append("\\end{tikzpicture}\n\\end{document}\n")
    return "\n".join(t)


def figure_no_match():
    """No keyword match in the schema layout: r_5 and r_6 rebut, everything unresolved (Medium)."""
    top = CH6_TOP
    t = [v4.PRE]
    t.append(r"\node[claim] (cite) at (-1.6,0.95) {$\mathrm{Cite}(y,x,c)$};")
    t.append(r"\node[claim] (part) at (-1.6,-0.95) {$\mathrm{IsPartOf}(w,x)$};")
    t.append(r"\node[conj] (prem) at (1.6,0) {$\land$};")
    t.append(r"\draw[line width=1pt] (cite.east) -| (prem.north);")
    t.append(r"\draw[line width=1pt] (part.east) -| (prem.south);")
    t.append(r"\node[claim,undec] (use) at (9.2,0) {$\mathrm{Use}(y,w)$};")
    t.append(r"\node[claim,undec] (neg) at (9.2,-2.9) {$\neg\mathrm{Use}(y,w)$};")
    t.append(r"\node[conj] (and) at (12.6,0) {$\land$};")
    t.append(rf"\node[claim] (uw) at (12.6,{top}) {{$\mathrm{{U}}(w)$}};")
    t.append(r"\node[claim,undec] (up) at (16.4,0) {$\mathrm{UP}(w,y)$};")
    t.append(r"\draw[inference,undecamber] (prem.east) -- node[above=4pt,text=undecamber] "
             r"{$r_5(y,x,c,w)$} (use.west);")
    t.append(r"\draw[inference,undecamber] (prem.-45) -- ++(0.45,-0.45) |- "
             r"node[pos=.75,below=4pt,text=undecamber] {$r_6(y,x,c,w)$} (neg.west);")
    t.append(r"\draw[rebut,undecamber] (use.south) -- "
             r"node[right=6pt,rel,text=undecamber] {rebut} (neg.north);")
    t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
    t.append(r"\draw[line width=1pt] (uw.south) -- (and.north);")
    t.append(r"\draw[inference,undecamber] (and.east) -- node[below=5pt,text=undecamber] "
             r"{$r_3(y,w)$} (up.west);")
    t.append(r"\path (part.west); \pgfgetlastxy{\lx}{\ly}")
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] at (\lx,{top + 2.0}) {{No Keyword Match}};")
    t.append(rf"\node[font=\Large,anchor=west] at (\lx,{top + 1.1:.2f}) "
             r"{$\mathrm{UP}(w,y)$ unresolved, at Medium Risk};")
    box = r"\node[claim,undec,minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {};"
    items = [(box, "unresolved", "text=undecamber", True),
             (r"\draw[inference] (0,0) -- (1.4,0) coordinate (m);", "defeasible inference", "", False),
             (r"\draw[rebut] (0,0) -- (1.4,0) coordinate (m);", "rebut", "", False)]
    t.append(r"\begin{scope}[yshift=-4.7cm,font=\large]")
    t.append(r"\coordinate (prev) at ($(\lx,0)+(0.2,0)$);")
    for i, (mark, text, colour, is_box) in enumerate(items):
        gap = "0" if i == 0 else "1.2cm"
        t.append(rf"\begin{{scope}}[shift={{([xshift={gap}]prev)}}] {mark} \end{{scope}}")
        t.append(rf"\node[anchor=west,{colour}] (lab{i}) at ({'m.east' if is_box else 'm'}) {{{text}}};")
        t.append(rf"\coordinate (prev) at (lab{i}.east);")
    t.append(r"\end{scope}")
    t.append("\\end{tikzpicture}\n\\end{document}\n")
    return "\n".join(t)


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--chapter", choices=["6", "7", "all"], default="all")
    args = parser.parse_args()
    jobs = []
    if args.chapter in ("6", "all"):
        jobs += [(name, figure_ch6(name), OUTPUT_CH6) for name in CH6]
    if args.chapter in ("7", "all"):
        jobs += [(name, figure(category), OUTPUT_CARDS) for name, category in CASES.items()]
        jobs += [(name, figure_ch6(name, spec, chapter7=True), OUTPUT)
                 for name, spec in CH7_UNDERCUT.items()]
        jobs.append(("protocol-level-citation", figure_protocol(), OUTPUT))
        jobs.append(("boltzmann", figure_protocol("w", "Affected Component"), OUTPUT))
        jobs.append(("scoped-to-other-steps", figure_scoped_other(), OUTPUT))
        jobs.append(("no-keyword-match", figure_no_match(), OUTPUT))
    with tempfile.TemporaryDirectory(prefix="reasoning-diagrams-v7-") as directory:
        render(jobs, Path(directory))


if __name__ == "__main__":
    main()
