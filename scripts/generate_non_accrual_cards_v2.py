"""Chapter 7 non-accrual cards v2 (2026-12-12): one citation context, at most one keyword match.

Layout follows the accrual cards v2 (generate_accrual_cards_v2.py). Each card shows the
single-occurrence reasoning schema v7 (output/defeasible-reasoning-v7/keyword-cards) for its kind:

  Affected Component   High        UP(w,y) justified
  Other Steps          Negligible  UP(w,y) defeated
  No Keyword Match     Medium      UP(w,y) unresolved
  Protocol Level       Medium      counted as No Keyword Match, plus the amber alternative
                                   assessment of Zheng et al. (2024): high risk

Usage: python3 generate_non_accrual_cards_v2.py             (all 121, plus manifest.csv)
       python3 generate_non_accrual_cards_v2.py --samples   (one card per kind, plus Chen 2021)
       python3 generate_non_accrual_cards_v2.py DOI ...
Output: output/non-accrual-assessment-cards-v2/ (all); output/non-accrual-card-previews-v2/ (others).
"""
import csv
import re
import subprocess
import sys
from html import unescape
from pathlib import Path
from tempfile import TemporaryDirectory

from generate_accrual_cards import SCRIPT
from generate_accrual_cards_v2 import ALTERNATIVE, VERDICT, highlight
from generate_assessment_cards import DEFAULT_METADATA, ROOT, read_rows
from generate_keyword_assessment_cards import BOLTZMANN, PROTOCOL, REDUCING, escape_context_tex
from generate_non_accrual_cards import non_accrual_cases

FIGURES = ROOT / "output" / "defeasible-reasoning-v7" / "keyword-cards"
OUTPUT = ROOT / "output" / "non-accrual-card-previews-v2"
FULL = ROOT / "output" / "non-accrual-assessment-cards-v2"
SILVER = ROOT / "data/DOI-10-13012-b2idb-4610831_v3/silver_standard.csv"
A, O, N, P = "Affected Component", "Other Steps", "No Keyword Match", "Protocol-Level Citation"

FIGURE = {A: "affected-component.png", O: "other-steps.png", N: "no-keyword-match.png",
          P: "no-keyword-match.png"}
LEVEL = {A: "High", O: "Negligible", N: "Medium", P: "Medium"}
SHOWN = {A: A, O: O, N: N, P: f"{P} (counted as No Keyword Match)"}
REASONING = {
    A: ("This publication cites the WJH protocol in 1 context, which points to the affected "
        "component. That citation supports the conclusion that the publication used the affected "
        "component, and it outweighs the argument that it did not."),
    O: ("This publication cites the WJH protocol in 1 context, which points to other steps. That "
        "undercuts the argument that the publication used the affected component, so the argument "
        "that it did not use it stands."),
    N: ("This publication cites the WJH protocol in 1 context, which has no keyword match. The "
        "arguments that the publication did and did not use the affected component rebut each "
        "other, and nothing settles the question."),
    P: ("This publication cites the WJH protocol in 1 context, which is a protocol-level citation "
        "(counted as no keyword match). Knowing that the publication used the protocol leaves open "
        "whether it used the affected component: the arguments that it did and did not rebut each "
        "other, and nothing settles the question."),
}


def kind(sentence):
    if BOLTZMANN.search(sentence) or SCRIPT.search(sentence):
        return A
    if REDUCING.search(sentence):
        return O
    if PROTOCOL.search(sentence):
        return P
    return N


def card_tex(doi, label, title, sentence):
    k = kind(sentence)
    return (r"""\documentclass[11pt]{article}
\usepackage{fontspec,graphicx,amsmath,xcolor}
\usepackage[active,tightpage]{preview}
\setmainfont{Times New Roman}
\setlength{\PreviewBorder}{4pt}
\definecolor{ink}{HTML}{243746}
\definecolor{elevating}{HTML}{17634F}
\definecolor{reducing}{HTML}{B42121}
\definecolor{protocol}{HTML}{B86E00}
\setlength{\parindent}{0pt}
\setlength{\fboxsep}{14pt}
\begin{document}\begin{preview}
\fcolorbox{ink}{white}{\begin{minipage}{6.2in}
\setlength{\emergencystretch}{2em}
{\Large\bfseries Assessment Card}\par
\textbf{""" + escape_context_tex(label) + r"""}\par
\textit{""" + escape_context_tex(title) + r"""}\par
{\small DOI: """ + escape_context_tex(doi) + r"""}\par
\medskip{\color{ink}\hrule}\medskip
\textbf{Citation context}\par {\small\itshape """ + SHOWN[k] + r"""}\par """ + highlight(sentence)
        + (ALTERNATIVE if k == P else "") + r"""
\par\medskip{\color{ink}\hrule}\medskip
{\large\bfseries Reasoning}\par\smallskip
""" + REASONING[k] + r"""\par\medskip
\begin{center}\includegraphics[width=0.8\linewidth]{\detokenize{""" + str(FIGURES / FIGURE[k]) + r"""}}\end{center}
\medskip{\color{ink}\hrule}\medskip
{\large\bfseries Verdict:} """ + VERDICT[LEVEL[k]] + r"""
\end{minipage}}
\end{preview}\end{document}
""")


def main(args):
    cases = list(non_accrual_cases(ROOT / "data/data_all.csv", ROOT / "results/chpt6-results.csv"))
    titles = {row["DOI"].strip().lower(): unescape(re.sub(r"<[^>]+>", "", row["Title"])).strip()
              for row in read_rows(DEFAULT_METADATA)}
    numbered = [(n, doi, label, sentence) for n, (doi, label, sentence, _, _) in enumerate(cases, 1)]
    if args == ["--samples"]:
        wanted, seen = [], set()
        for row in numbered:
            k = kind(row[3])
            if k not in seen and (k != P or row[2].startswith("Chen")):
                seen.add(k)
                wanted.append(row)
    elif args:
        dois = {d.lower() for d in args}
        wanted = [row for row in numbered if row[1] in dois]
    else:
        wanted = numbered
    out = OUTPUT if args else FULL
    out.mkdir(parents=True, exist_ok=True)
    silver = {r["DOI"].strip().lower(): r["Silver Standard"] for r in read_rows(SILVER)}
    manifest = []
    with TemporaryDirectory(prefix="non-accrual-cards-v2-") as directory:
        work = Path(directory)
        for number, doi, label, sentence in wanted:
            (work / "card.tex").write_text(card_tex(doi, label, titles[doi], sentence), encoding="utf-8")
            result = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "card.tex"],
                                    cwd=work, capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(f"LaTeX failed for {doi}\n{result.stdout[-3000:]}")
            stem = f"{number:03d}_" + re.sub(r"[^a-z0-9.-]+", "_", doi)
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "200",
                            str(work / "card.pdf"), str(out / stem)], check=True)
            k = kind(sentence)
            manifest.append({"number": number, "DOI": doi, "citation": label, "kind": k,
                             "verdict": LEVEL[k], "alternative_zheng_2024": "High" if k == P else "",
                             "human_silver_standard": silver.get(doi, ""), "png": stem + ".png"})
            print(out / f"{stem}.png", label, k, LEVEL[k], flush=True)
    if not args:
        with (FULL / "manifest.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(manifest[0]))
            writer.writeheader()
            writer.writerows(manifest)


if __name__ == "__main__":
    main(sys.argv[1:])
