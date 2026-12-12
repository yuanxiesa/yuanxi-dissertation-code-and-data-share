"""Draft figures (2026-12-11): the protocol-level path through Use(y,x), and two ways to name its rules.

Protocol-level path (user, 2026-12-11):
  r_4(y,x,c,x): CitationScopedTo(y,x,c,x) => Use(y,x)
  Use(y,x) AND IsPartOf(w,x) => Use(y,w)   and   => not Use(y,w)   (unranked)

Option A: new rules r_7(y,x,w) / r_8(y,x,w) for that step; r_5/r_6 stay Cite-based (per occurrence),
          and r_2(y,x,c): Cite(y,x,c) => Use(y,x) also feeds Use(y,x).
Option B: r_5/r_6 are redefined to start from Use(y,x), so r_5(y,x,w), r_6(y,x,w) carry no c;
          every occurrence reaches Use(y,x) (r_2 or r_4), and u_4 undercuts r_5(y,x,w).

Figures: 00 the protocol-level path alone; 05a/10a Option A; 05b/10b Option B.
Output: output/accrual-rules-v5-drafts/.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from generate_accrual_rule_figures import ROOT
from generate_accrual_rule_figures_v4 import PRE, TOP

OUTPUT = ROOT / "output" / "accrual-rules-v5-drafts"
USE = (3.0, -2.8)
NEG = (-1.5, -5.1)
STYLE = {"just": "justified", "undec": "undec", "def": "defeated"}
LINE = {"just": "", "undec": ",undecamber", "def": ",defline"}
TEXT = {"just": "", "undec": ",text=undecamber", "def": ",text=attackred"}


def head(t, title, use, neg, x0=-15.4):
    """Title, Use(y,w), not-Use, U(w), r_3 and UP(w,y)."""
    t.append(rf"\node[font=\LARGE\bfseries,anchor=west] at ({x0},{TOP + 2.0}) {{{title}}};")
    t.append(rf"\node[claim,{STYLE[use]}] (use) at {USE} {{$\mathrm{{Use}}(y,w)$}};")
    t.append(rf"\node[claim,{STYLE[neg]}] (neg) at {NEG} {{$\neg\mathrm{{Use}}(y,w)$}};")
    t.append(rf"\node[claim] (uw) at (9.0,{TOP}) {{$\mathrm{{U}}(w)$}};")
    t.append(rf"\node[conj] (and) at (9.0,{USE[1]}) {{$\land$}};")
    t.append(rf"\node[claim,{STYLE[use]}] (up) at (13.2,{USE[1]}) {{$\mathrm{{UP}}(w,y)$}};")
    t.append(r"\draw[line width=1pt] (use.east) -- (and.west);")
    t.append(r"\draw[line width=1pt] (uw.south) -- (and.north);")
    t.append(rf"\draw[inference{LINE[use]}] (and.east) -- node[below=5pt{TEXT[use]}] {{$r_3(y,w)$}} (up.west);")
    if use == "undec":
        t.append(r"\draw[rebut,undecamber] (use.south west) -- node[left=6pt,rel,text=undecamber] {rebut} (neg.north east);")
    elif use == "def":
        pass  # no standing argument for Use(y,w): nothing to rebut
    t.append(r"\coordinate (uses) at ([xshift=-0.6cm]use.south);")


def lane(t, k, y, top, top_style, rule_pos, rule_neg, s_pos, s_neg, to_use, to_neg, lab=".8"):
    """Two premises joined by a conjunction; rule_pos to Use(y,w), rule_neg to not-Use(y,w)."""
    t.append(rf"\node[claim] (top{k}) at (-13.6,{y + 1.15:.2f}) {{{top[0]}}};")
    t.append(rf"\node[claim] (bot{k}) at (-13.6,{y - 1.15:.2f}) {{{top[1]}}};")
    t.append(rf"\node[conj] (prem{k}) at (-10.3,{y:.2f}) {{$\land$}};")
    t.append(rf"\draw[line width=1pt] (top{k}.east) -| (prem{k}.north);")
    t.append(rf"\draw[line width=1pt] (bot{k}.east) -| (prem{k}.south);")
    if to_use == "west":
        t.append(rf"\draw[inference{LINE[s_pos]}] (prem{k}.east) -- node[pos={lab},above=4pt{TEXT[s_pos]}] "
                 rf"{{{rule_pos}}} (use.west);")
    else:  # into Use(y,w) from below, at x = to_use
        t.append(rf"\draw[inference{LINE[s_pos]}] (prem{k}.east) -- node[pos=.6,below=5pt{TEXT[s_pos]}] "
                 rf"{{{rule_pos}}} ({to_use},{y:.2f}) -- ({to_use},{USE[1] - 0.63:.2f});")
    if to_neg == "north":
        t.append(rf"\draw[inference{LINE[s_neg]}] (prem{k}.-45) -- ++(0.5,-0.5) coordinate (b{k}) -- "
                 rf"node[pos=.45,below=4pt{TEXT[s_neg]}] {{{rule_neg}}} (b{k} -| neg) -- (neg.north);")
    else:  # from below, at x offset to_neg from the centre of not-Use
        t.append(rf"\coordinate (n{k}) at ([xshift={to_neg}cm]neg.south);")
        t.append(rf"\draw[inference{LINE[s_neg]}] (prem{k}.45) -- ++(0.5,0.5) coordinate (b{k}) -- "
                 rf"node[pos=.45,above=4pt{TEXT[s_neg]}] {{{rule_neg}}} "
                 rf"(b{k} -| n{k}) -- (n{k});")


def undercut_top(t, name, x, cut, label):
    t.append(rf"\node[attack] (ev{name}) at ({cut} |- 0,{TOP}) {{{label}}};")
    t.append(rf"\draw[attackline,attackred] (ev{name}.south) -- node[right=5pt,rel,"
             rf"text=attackred] {{undercuts ($u_4$)}} ({cut});")


def undercut_below(t, name, cut, label, dy=-2.2):
    t.append(rf"\node[attack] (ev{name}) at ($({cut})+(0,{dy})$) {{{label}}};")
    t.append(rf"\draw[attackline,attackred] (ev{name}.north) -- node[right=5pt,rel,text=attackred] "
             rf"{{undercuts ($u_4$)}} ({cut});")


def legend(t, bottom, boxes, lines):
    box = r"\node[claim,{},minimum width=1.6cm,minimum height=.8cm,anchor=west] (m) at (0,0) {{}};"
    line = r"\draw[{}] (0,0) -- (1.4,0) coordinate (m);"
    names = {"just": ("justified", ""), "undec": ("unresolved", "text=undecamber"),
             "def": ("defeated", "text=attackred")}
    items = [(box.format(STYLE[b]), *names[b], True) for b in boxes]
    lab = {"inference": "defeasible inference", "attackline,black": "undercut", "rebut": "rebut"}
    items += [(line.format(s), lab[s], "", False) for s in lines]
    t.append(rf"\begin{{scope}}[yshift={bottom:.2f}cm,font=\large]")
    t.append(r"\coordinate (prev) at (-15.2,0);")
    for i, (mark, label, colour, is_box) in enumerate(items):
        gap = "0" if i == 0 else "1.2cm"
        t.append(rf"\begin{{scope}}[shift={{([xshift={gap}]prev)}}] {mark} \end{{scope}}")
        t.append(rf"\node[anchor=west,{colour}] (lab{i}) at ({'m.east' if is_box else 'm'}) {{{label}}};")
        t.append(rf"\coordinate (prev) at (lab{i}.east);")
    t.append(r"\end{scope}")


def end(t):
    t.append("\\end{tikzpicture}\n\\end{document}\n")
    return "\n".join(t)


USEX = (r"$\mathrm{IsPartOf}(w,x)$", r"$\mathrm{Use}(y,x)$")  # top / bottom of the Use(y,x) lane
SCOPED_X = r"$\mathrm{{CitationScopedTo}}(y,x,{c},x)$"
CITE = r"$\mathrm{{Cite}}(y,x,{c})$"
OTHERBOX = r"$\mathrm{{CitationScopedToOther}}(y,x,{c},w)$"


def feeder(t, name, x, y, label, kind, rule, target):
    """A premise below the Use(y,x) box with an arrow up into it."""
    style = "support,justified" if kind == "scoped" else "claim"
    colour = ",supportgreen" if kind == "scoped" else ""
    text = ",text=supportgreen" if kind == "scoped" else ""
    t.append(rf"\node[{style}] ({name}) at ({x},{y}) {{{label}}};")
    t.append(rf"\draw[inference{colour}] ({name}.north) -- node[right=4pt{text}] {{{rule}}} ({target});")


def protocol_alone():
    t = [PRE]
    head(t, r"Protocol Level: CitationScopedTo$(y,x,c,x)$ through Use$(y,x)$", "undec", "undec")
    lane(t, 0, USE[1], USEX, "justified", r"$r_7(y,x,w)$", r"$r_8(y,x,w)$", "undec", "undec", "west", "north")
    feeder(t, "f0", -13.6, -7.4, SCOPED_X.format(c="c"), "scoped", r"$r_4(y,x,c,x)$", "bot0.south")
    legend(t, -10.2, ["just", "undec"], ["inference", "rebut"])
    return end(t)


def option_a(row):
    """Cite-based r_5/r_6 lanes per occurrence, plus the Use(y,x) lane with r_7/r_8."""
    t = [PRE]
    if row == 5:
        head(t, r"Option A \quad Other Steps $\times$ Protocol Level", "undec", "undec", x0=-17.4)
        lane(t, 0, USE[1], (CITE.format(c="c_1"), r"$\mathrm{IsPartOf}(w,x)$"), "",
             r"$r_5(y,x,c_1,w)$", r"$r_6(y,x,c_1,w)$", "def", "undec", "west", "north")
        t.append(r"\coordinate (cut0) at ($(prem0.east)!.42!(use.west)+(0,0.25)$);")
        undercut_top(t, 0, "-5.0", "cut0", OTHERBOX.format(c="c_1"))
        lane(t, 1, -7.4, USEX, "justified", r"$r_7(y,x,w)$", r"$r_8(y,x,w)$", "undec", "undec", "2.4", "0")
        feeder(t, "f1", -13.6, -11.6, SCOPED_X.format(c="c_2"), "scoped", r"$r_4(y,x,c_2,x)$", "bot1.south")
        t.append(r"\draw[inference] (top0.west) -- ++(-1.1,0) |- node[pos=.25,left=4pt] {$r_2(y,x,c_1)$} "
                 r"([yshift=-0.2cm]bot1.west);")
        legend(t, -14.6, ["just", "undec", "def"], ["inference", "attackline,black", "rebut"])
    else:
        head(t, r"Option A \quad Other Steps $\times$ Other Steps", "undec", "undec", x0=-17.4)
        lane(t, 0, USE[1], (CITE.format(c="c_1"), r"$\mathrm{IsPartOf}(w,x)$"), "",
             r"$r_5(y,x,c_1,w)$", r"$r_6(y,x,c_1,w)$", "def", "undec", "west", "north")
        t.append(r"\coordinate (cut0) at ($(prem0.east)!.42!(use.west)+(0,0.25)$);")
        undercut_top(t, 0, "-5.0", "cut0", OTHERBOX.format(c="c_1"))
        lane(t, 1, -7.4, (CITE.format(c="c_2"), r"$\mathrm{IsPartOf}(w,x)$"), "",
             r"$r_5(y,x,c_2,w)$", r"$r_6(y,x,c_2,w)$", "def", "undec", "2.4", "0")
        t.append(r"\coordinate (cut1) at (-6.5,-7.65);")
        undercut_below(t, 1, "cut1", OTHERBOX.format(c="c_2"))
        lane(t, 2, -13.4, USEX, "justified", r"$r_7(y,x,w)$", r"$r_8(y,x,w)$", "undec", "undec", "3.6", "0.6")
        t.append(r"\draw[inference] (top0.west) -- ++(-1.1,0) |- node[pos=.3,sloped,fill=white,inner sep=2pt] {$r_2(y,x,c_1)$} "
                 r"([yshift=-0.25cm]bot2.west);")
        t.append(r"\draw[inference] (top1.west) -- ++(-0.5,0) |- node[pos=.4,sloped,fill=white,inner sep=2pt] {$r_2(y,x,c_2)$} "
                 r"([yshift=0.25cm]bot2.west);")
        legend(t, -17.4, ["just", "undec", "def"], ["inference", "attackline,black", "rebut"])
    return end(t)


def option_b(row):
    """Every occurrence reaches Use(y,x); r_5(y,x,w) / r_6(y,x,w) carry no c; u_4 undercuts r_5(y,x,w)."""
    t = [PRE]
    pair = "Other Steps $\\times$ Protocol Level" if row == 5 else "Other Steps $\\times$ Other Steps"
    head(t, rf"Option B \quad {pair}", "def", "just", x0=-18.4)
    lane(t, 0, USE[1], USEX, "justified", r"$r_5(y,x,w)$", r"$r_6(y,x,w)$", "def", "just", "west", "north",
         lab=".8" if row == 5 else ".45")
    feeder(t, "f0", -16.4, -7.6, CITE.format(c="c_1"), "cite", r"$r_2(y,x,c_1)$", "[xshift=-0.6cm]bot0.south")
    if row == 5:
        feeder(t, "f1", -10.6, -7.6, SCOPED_X.format(c="c_2"), "scoped", r"$r_4(y,x,c_2,x)$",
               "[xshift=0.6cm]bot0.south")
        t.append(r"\coordinate (cut0) at ($(prem0.east)!.42!(use.west)+(0,0.25)$);")
        undercut_top(t, 0, "-5.0", "cut0", OTHERBOX.format(c="c_1"))
    else:
        feeder(t, "f1", -10.6, -7.6, CITE.format(c="c_2"), "cite", r"$r_2(y,x,c_2)$",
               "[xshift=0.6cm]bot0.south")
        t.append(r"\coordinate (cut0) at ($(prem0.east)!.06!(use.west)+(0,0.25)$);")
        t.append(r"\coordinate (cut1) at ($(prem0.east)!.76!(use.west)+(0,0.25)$);")
        undercut_top(t, 0, "-7.4", "cut0", OTHERBOX.format(c="c_1"))
        undercut_top(t, 1, "-0.6", "cut1", OTHERBOX.format(c="c_2"))
    legend(t, -10.4, ["just", "def"], ["inference", "attackline,black"])
    return end(t)


FIGURES = {
    "00-protocol-level-path": protocol_alone,
    "05a-option-a-other-x-protocol": lambda: option_a(5),
    "10a-option-a-other-x-other": lambda: option_a(10),
    "05b-option-b-other-x-protocol": lambda: option_b(5),
    "10b-option-b-other-x-other": lambda: option_b(10),
}


def main(only=()):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="accrual-v5-drafts-") as directory:
        work = Path(directory)
        for name, build in FIGURES.items():
            if only and not any(name.startswith(o) for o in only):
                continue
            source = work / f"{name}.tex"
            source.write_text(build(), encoding="utf-8")
            result = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", source.name],
                                    cwd=work, capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(f"Could not render {name}:\n{result.stdout[-3000:]}")
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "200",
                            str(work / f"{name}.pdf"), str(OUTPUT / name)], check=True)
            print(OUTPUT / f"{name}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
