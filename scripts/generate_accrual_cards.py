"""Render the initial Chapter 7 accrual review cards, with blank verdicts."""

import argparse
from collections import Counter, defaultdict
import csv
from html import unescape
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from generate_assessment_cards import DEFAULT_METADATA, ROOT, read_rows
from generate_keyword_assessment_cards import (
    BOLTZMANN, ELEVATING, PROTOCOL, REDUCING, assess_context, escape_context_tex,
    keyword_pattern,
)
from generate_non_accrual_cards import DEFAULT_INFERENCE

SCRIPT = keyword_pattern("Python script; Script D", plural_phrases=("Python script",))
FIGURES = ROOT / "output/defeasible-reasoning-v4"

SCHEMAS = (
    (BOLTZMANN, "Boltzmann-weighted averaging", "boltzmann.png",
     "Possible strengthener for use of the affected step. Check whether the WJH citation covers the averaging."),
    (PROTOCOL, "Protocol-level citation", "protocol-level-citation.png",
     "Possible strengthener for protocol use. Check whether the WJH citation covers the overall method."),
    (SCRIPT, "Python script: citation scoped to an affected step", "boltzmann.png",
     "Possible strengthener for use of the affected script. In this diagram, w denotes the script. "
     "Check whether the authors used the WJH script for averaging."),
    (REDUCING, "Citation scoped to other steps", "scoped-to-other-steps.png",
     "Possible defeater of the inference from this citation to use of the affected component. "
     "Check whether the WJH citation is scoped to another operation and excludes the affected component."),
)


def accrual_cases(context_path, results_path):
    labels = {
        row["DOI"].strip().lower(): row["citation_label"]
        for row in read_rows(results_path) if row["verdict"] == "at risk"
    }
    contexts = defaultdict(list)
    for row in read_rows(context_path):
        doi = row["DOI"].strip().lower()
        sentence = row["Citation context (sent)"].strip()
        if doi in labels and sentence:
            contexts[doi].append((row["CC_ID"].strip(), sentence))
    missing = labels.keys() - contexts.keys()
    if missing:
        raise ValueError("Missing citation sentences for " + ", ".join(sorted(missing)))

    for doi, sentences in sorted(contexts.items()):
        matches = sum(len(pattern.findall(sentence)) for _, sentence in sentences
                      for pattern in (ELEVATING, REDUCING))
        if len(sentences) > 1 or matches > 1:
            yield doi, labels[doi], sentences


def context_tex(number, context_id, sentence):
    kinds, block = assess_context(sentence, number, tex=True)
    category = {
        frozenset(): "No hit",
        frozenset({"elevating"}): "Risk-elevating only",
        frozenset({"reducing"}): "Risk-reducing only",
        frozenset({"elevating", "reducing"}): "Both risk-elevating and risk-reducing",
    }[frozenset(kinds)]
    highlighted = block.split("\n", 1)[1]
    panels = []
    for pattern, heading, filename, note in SCHEMAS:
        if pattern.search(sentence):
            panels.append(
                rf"\textbf{{{heading}}}\par " + escape_context_tex(note) + r"\par "
            )
            figure = FIGURES / filename
            panels.append(rf"\includegraphics[width=\linewidth]{{\detokenize{{{figure}}}}}\par")
    if not panels:
        panels.extend((
            r"No strengthener or defeater cue detected by the keyword dictionaries.\par",
            DEFAULT_INFERENCE,
        ))

    return (
        rf"\textbf{{Context {number} ({escape_context_tex(context_id)})}}\par "
        + rf"{{\small {category}}}\par " + highlighted + "\n" + "\n".join(panels)
    )


def card_tex(doi, label, title, contexts):
    body = "\n\\par\\medskip{\\color{ink!30}\\hrule}\\medskip\n".join(
        context_tex(number, context_id, sentence)
        for number, (context_id, sentence) in enumerate(contexts, 1)
    )
    return r"""\documentclass[11pt]{article}
\usepackage{fontspec,graphicx,amsmath,xcolor,tikz}
\usetikzlibrary{arrows.meta,positioning}
\usepackage[active,tightpage]{preview}
\setmainfont{Times New Roman}
\setlength{\PreviewBorder}{4pt}
\definecolor{ink}{HTML}{243746}
\definecolor{elevating}{HTML}{17634F}
\definecolor{reducing}{HTML}{B42121}
\setlength{\parindent}{0pt}
\setlength{\fboxsep}{14pt}
\begin{document}\begin{preview}
\fcolorbox{ink}{white}{\begin{minipage}{5.4in}
\setlength{\emergencystretch}{2em}
{\Large\bfseries Assessment Card}\par
\textbf{""" + escape_context_tex(label) + r"""}\par
\textit{""" + escape_context_tex(title) + r"""}\par
{\small DOI: """ + escape_context_tex(doi) + r"""}\par
\medskip{\color{ink}\hrule}\medskip
""" + body + r"""
\par\medskip{\color{ink}\hrule}\medskip
{\large\bfseries Verdict:}
\end{minipage}}
\end{preview}\end{document}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contexts", type=Path, default=ROOT / "data/data_all.csv")
    parser.add_argument("--results", type=Path, default=ROOT / "results/chpt6-results.csv")
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output/accrual-assessment-cards")
    parser.add_argument("--count-only", action="store_true")
    args = parser.parse_args()

    cases = list(accrual_cases(args.contexts, args.results))
    counts = Counter(len(contexts) > 1 for _, _, contexts in cases)
    print(f"{len(cases)} publications ({counts[True]} multiple sentences, "
          f"{counts[False]} multiple matches in one sentence)", flush=True)
    if args.count_only:
        return

    titles = {
        row["DOI"].strip().lower(): unescape(re.sub(r"<[^>]+>", "", row["Title"])).strip()
        for row in read_rows(args.metadata)
    }
    missing = [doi for doi, *_ in cases if not titles.get(doi)]
    if missing:
        parser.error("Missing publication titles for " + ", ".join(missing))

    manifest = []
    with TemporaryDirectory(prefix="accrual-cards-") as directory:
        work = Path(directory)
        for number, (doi, label, contexts) in enumerate(cases, 1):
            source = card_tex(doi, label, titles[doi], contexts)
            (work / "card.tex").write_text(source, encoding="utf-8")
            result = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "card.tex"],
                cwd=work, capture_output=True, text=True,
            )
            if result.returncode:
                raise RuntimeError(f"LaTeX failed for {doi}\n{result.stdout[-4000:]}")
            stem = f"{number:03d}_" + re.sub(r"[^a-z0-9.-]+", "_", doi)
            subprocess.run(
                ["pdftoppm", "-png", "-singlefile", "-r", "300",
                 str(work / "card.pdf"), str(work / stem)],
                check=True,
            )
            manifest.append({"DOI": doi, "citation": label,
                             "context_ids": " ".join(context_id for context_id, _ in contexts),
                             "verdict": "", "png": stem + ".png"})

        args.output_dir.mkdir(parents=True, exist_ok=True)
        for row in manifest:
            (work / row["png"]).replace(args.output_dir / row["png"])
        with (args.output_dir / "manifest.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["DOI", "citation", "context_ids", "verdict", "png"])
            writer.writeheader()
            writer.writerows(manifest)


if __name__ == "__main__":
    main()
