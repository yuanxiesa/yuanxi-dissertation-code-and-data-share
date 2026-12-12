"""Render rules-of-accrual v5: the six pairwise cases of three occurrence types.

Final decision (2026-12-11): a protocol-level citation is a plain Cite(y,x,c), with no special
predicate or rule, so it is left out of the pairwise figures. The rules and drawing are those
of v4 (generate_accrual_rule_figures_v4.py); only the set of rows and their numbering change.
Three types (Affected Component, Other Steps, No Keyword Match) give six pairs, numbered as in
Figure fig:pairwise-interactions.

Usage: python3 generate_accrual_rule_figures_v5.py [row ...]   (no rows = all; 0 = full schema)
Output: output/accrual-rules-v5/.  The exploratory drafts stay in output/accrual-rules-v5-drafts/.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

import generate_accrual_rule_figures_v4 as v4
from generate_accrual_rule_figures import AFFECTED, NOHIT, OTHER, ROOT

OUTPUT = ROOT / "output" / "accrual-rules-v5"
ROWS = {
    1: (AFFECTED, AFFECTED),
    2: (AFFECTED, OTHER),
    3: (AFFECTED, NOHIT),
    4: (OTHER, NOHIT),
    5: (NOHIT, NOHIT),
    6: (OTHER, OTHER),
}
STATUS = {"High": "justified", "Medium": "unresolved", "Negligible": "defeated"}
RISK = {"High": "High Risk", "Medium": "Medium Risk", "Negligible": "Negligible Risk"}


def figure(pair):
    """v4 figure with a status line under the title: the status of UP(w,y) and the risk level."""
    level = v4.tier(pair)
    source = v4.figure(pair)
    title_y = v4.TOP + 2.0
    marker = rf"\node[font=\LARGE\bfseries,anchor=west] at (-15.4,{title_y}) "
    assert marker in source
    line = rf"$\mathrm{{UP}}(w,y)$ {STATUS[level]}, at {RISK[level]}"
    subtitle = rf"\node[font=\Large,anchor=west] at (-15.4,{title_y - 0.9:.2f}) {{{line}}};" + "\n"
    return source.replace(marker, subtitle + marker, 1)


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
    with tempfile.TemporaryDirectory(prefix="accrual-rules-v5-") as directory:
        work = Path(directory)
        if not only or 0 in only:
            render("00-schema", v4.schema(), work)
        for row, pair in ROWS.items():
            name = f"{row:02d}-{v4.SLUG[pair[0]]}-x-{v4.SLUG[pair[1]]}"
            level = v4.tier(pair)
            rows.append({"row": row, "figure": f"{name}.png", "c_1": v4.TITLE[pair[0]],
                         "c_2": v4.TITLE[pair[1]], "use_status": STATUS[level], "tier": level})
            if not only or row in only:
                render(name, figure(pair), work)
    with (OUTPUT / "manifest.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main({int(a) for a in sys.argv[1:]})
