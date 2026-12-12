"""Sample Chapter 7 accrual card (2026-12-11): context types plus one two-way interaction figure.

Each citation context is typed as Affected Component, Other Steps or No Keyword Match (a
protocol-level match counts as No Keyword Match). The verdict shows the pairwise figure from
output/accrual-rules-v5 for the types present. A publication with all three types gets the
Affected Component x Other Steps figure, and the text explains why the No Keyword Match
contexts do not change the result (two-way interactions suffice).

Usage: python3 generate_accrual_cards_v2.py [DOI ...]   (no DOI = all accrual publications)
Output: output/accrual-assessment-cards-v2/.
"""
import csv
import re
import subprocess
import sys
from html import unescape
from pathlib import Path
from tempfile import TemporaryDirectory

from generate_accrual_cards import SCRIPT, accrual_cases
from generate_assessment_cards import DEFAULT_METADATA, ROOT, read_rows
from generate_keyword_assessment_cards import BOLTZMANN, PROTOCOL, REDUCING, escape_context_tex

FIGURES = ROOT / "output" / "accrual-rules-v5"
OUTPUT = ROOT / "output" / "accrual-assessment-cards-v2"
A, O, N = "Affected Component", "Other Steps", "No Keyword Match"
P = "Protocol-Level Citation"  # counted as N in the reasoning

FIGURE = {  # types present -> (figure number, file)
    frozenset({A}): (1, "01-affected-x-affected.png"),
    frozenset({A, O}): (2, "02-affected-x-other.png"),
    frozenset({A, N}): (3, "03-affected-x-no-match.png"),
    frozenset({O, N}): (4, "04-other-x-no-match.png"),
    frozenset({N}): (5, "05-no-match-x-no-match.png"),
    frozenset({O}): (6, "06-other-x-other.png"),
}
TRIPLE = [(2, "02-affected-x-other.png"), (3, "03-affected-x-no-match.png"),
          (4, "04-other-x-no-match.png")]  # justified pairs first, the unresolved pair last
VERDICT = {
    "High": r"High risk: $\mathrm{UP}(w,y)$ is justified.",
    "Medium": r"Medium risk: $\mathrm{UP}(w,y)$ is unresolved.",
    "Negligible": r"Negligible risk: $\mathrm{UP}(w,y)$ is defeated.",
}


def context_types(sentence):
    """Types shown on the card; P is counted as N when contexts are compared."""
    types = []
    if BOLTZMANN.search(sentence) or SCRIPT.search(sentence):
        types.append(A)
    if REDUCING.search(sentence):
        types.append(O)
    if PROTOCOL.search(sentence):
        types.append(P)
    return types or [N]


def highlight(sentence):
    """Colour keywords by type: affected green, other steps red, protocol level amber."""
    found = sorted((m.start(), m.end(), colour)
                   for pattern, colour in ((BOLTZMANN, "elevating"), (SCRIPT, "elevating"),
                                           (REDUCING, "reducing"), (PROTOCOL, "protocol"))
                   for m in pattern.finditer(sentence))
    out, position = [], 0
    for start, end, colour in found:
        if start < position:
            continue
        out += [escape_context_tex(sentence[position:start]),
                rf"{{\color{{{colour}}}\bfseries {escape_context_tex(sentence[start:end])}}}"]
        position = end
    return "".join(out + [escape_context_tex(sentence[position:])])


ALTERNATIVE = (
    r"\par\smallskip{\setlength{\fboxsep}{7pt}\fcolorbox{protocol}{protocol!8}{\begin{minipage}{\dimexpr\linewidth-2\fboxsep\relax}"
    r"\small\textbf{Alternative assessment.} Zheng et al. (2024) treated protocol-level citations "
    r"(``general citations'') as risk-elevating. Under that rule, this context would put the publication at "
    r"\textbf{high risk}. That assessment is more conservative: it flags more publications so as to miss fewer that are truly at risk (fewer false negatives)."
    r"\end{minipage}}}")


def level(present):
    if A in present:
        return "High"
    return "Negligible" if present == {O} else "Medium"


NOUN = {A: "the affected component", O: "other steps", N: "no keyword match"}
KIND = {A: A, O: O, N: N, P: N}


COUNTED = "is counted as no keyword match"


def explanation(present, counts):
    """counts: contexts by their deciding kind (A, O, P = protocol-level only, N); '_alsoP' = contexts
    whose protocol-level keyword sits beside an affected or other-steps keyword."""
    total = counts["_contexts"]
    def phrase(t):
        n, many = counts[t], counts[t] > 1
        if t == N:
            return f"{n} {'have' if many else 'has'} no keyword match"
        if t == P:
            return f"{n} {'are protocol-level citations' if many else 'is a protocol-level citation'} (counted as no keyword match)"
        return f"{n} {'point' if many else 'points'} to {NOUN[t]}"
    parts = [phrase(t) for t in (A, O, P, N) if counts.get(t)]
    listed = ", ".join(parts[:-1]) + (", and " if len(parts) > 2 else " and ") + parts[-1] \
        if len(parts) > 1 else parts[0]
    if total == 1:
        text = [f"This publication cites the WJH protocol in 1 context, which {listed.split(' ', 1)[1]}."]
    else:
        text = [f"This publication cites the WJH protocol in {total} contexts: {listed}."]
    also = counts.get("_alsoP", 0)
    if also and total == 1:
        text.append(f"That context also contains a protocol-level keyword, which {COUNTED}. "
                    f"Within one citation, the {'affected-component' if counts.get(A) else 'other-steps'} "
                    "keyword decides.")
    elif also:
        text.append(f"{'One' if also == 1 else also} of {'these contexts' if total > 1 else 'them'} also "
                    f"contain{'s' if also == 1 else ''} a protocol-level keyword, which {COUNTED}.")
    text.append("Contexts of the same kind repeat the same argument, so only the kinds need comparing."
                if total > 1 else "")
    if present == {A, O, N}:
        text.append("With three kinds, we compare them two at a time.")
    return " ".join(t for t in text if t)


COMBINE = (
    "Two of the three pairs are at \\textbf{high risk}. The third pair (Other Steps $\\times$ No Keyword Match) "
    "stays unresolved because nothing in that pair defeats the argument that the affected component "
    "was not used. In this publication, the citations that point to the affected component do defeat "
    "that argument. So the high-risk result stands.")


CARD_INFO = {}  # filled by card_tex for the manifest


SAME_CONTEXT = {
    "a": ("This publication cites the WJH protocol in 1 context. That context points to other steps and "
          "also contains a protocol-level keyword. In this version, the protocol-level keyword is counted as "
          "a separate citation with no keyword match, so the two kinds are compared."),
    "b": ("This publication cites the WJH protocol in 1 context. That context points to other steps and "
          "also contains a protocol-level keyword. Because both keywords are in the same citation, the "
          "protocol-level keyword does not add a separate argument: the citation counts as pointing to "
          "other steps."),
}


def card_tex(doi, label, title, contexts, version=None):
    """version None: standard card. 'a'/'b': the two readings of a single context with O and P."""
    blocks, counts, present = [], {}, set()
    for number, (context_id, sentence) in enumerate(contexts, 1):
        types = context_types(sentence)
        # one citation, one deciding kind: affected > other steps > protocol level / no match
        decide = A if A in types else O if O in types else P if P in types else N
        if version == "a":  # superseded reading: protocol keyword as a separate no-match citation
            present.update(KIND[t] for t in types)
        else:
            present.add(KIND[decide])
        counts[decide] = counts.get(decide, 0) + 1
        if P in types and decide != P:
            counts["_alsoP"] = counts.get("_alsoP", 0) + 1
        note = ("counted as No Keyword Match" if decide == P
                else "the protocol-level keyword is counted as no keyword match")
        shown_types = " and ".join(t + (f" ({note})" if t == P else "") for t in types)
        blocks.append(rf"\textbf{{Context {number} ({escape_context_tex(context_id)})}}\par "
                      rf"{{\small\itshape {shown_types}}}\par " + highlight(sentence)
                      + (ALTERNATIVE if P in types else ""))
    counts["_contexts"] = len(contexts)
    risk = level(present)
    figures = TRIPLE if present == {A, O, N} else [FIGURE[frozenset(present)]]
    shown = "\n".join(
        rf"\begin{{center}}\includegraphics[width=0.8\linewidth]{{\detokenize{{{FIGURES / f}}}}}\par"
        rf"{{\small Pairwise interaction figure {n}.}}\end{{center}}" for n, f in figures)
    if present == {A, O, N}:
        shown += "\n" + COMBINE + r"\par"
    body = "\n\\par\\smallskip{\\color{ink!30}\\hrule}\\smallskip\n".join(blocks)
    CARD_INFO.update(risk=risk, kinds=" + ".join(k for k in (A, O, N) if k in present),
                     protocol=any(PROTOCOL.search(sentence) for _, sentence in contexts))
    return r"""\documentclass[11pt]{article}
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
""" + body + r"""
\par\medskip{\color{ink}\hrule}\medskip
{\large\bfseries Reasoning}\par\smallskip
""" + (SAME_CONTEXT[version] if version else explanation(present, counts)) + r"""\par\medskip
""" + shown + r"""
\medskip{\color{ink}\hrule}\medskip
{\large\bfseries Verdict:} """ + VERDICT[risk] + r"""
\end{minipage}}
\end{preview}\end{document}
"""


def main(dois):
    """Render the cards for the given DOIs, or for every accrual publication when none are given."""
    cases = list(accrual_cases(ROOT / "data/data_all.csv", ROOT / "results/chpt6-results.csv"))
    titles = {row["DOI"].strip().lower(): unescape(re.sub(r"<[^>]+>", "", row["Title"])).strip()
              for row in read_rows(DEFAULT_METADATA)}
    wanted = {d.lower() for d in dois}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    with TemporaryDirectory(prefix="accrual-cards-v2-") as directory:
        work = Path(directory)
        for number, (doi, label, contexts) in enumerate(cases, 1):
            if wanted and doi not in wanted:
                continue
            (work / "card.tex").write_text(card_tex(doi, label, titles[doi], contexts), encoding="utf-8")
            result = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "card.tex"],
                                    cwd=work, capture_output=True, text=True)
            if result.returncode:
                raise RuntimeError(f"LaTeX failed for {doi}\n{result.stdout[-3000:]}")
            stem = f"{number:03d}_" + re.sub(r"[^a-z0-9.-]+", "_", doi)
            subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "200",
                            str(work / "card.pdf"), str(OUTPUT / stem)], check=True)
            manifest.append({"number": number, "DOI": doi, "citation": label,
                             "contexts": len(contexts), "kinds": CARD_INFO["kinds"],
                             "verdict": CARD_INFO["risk"],
                             "protocol_level": "yes" if CARD_INFO["protocol"] else "",
                             "alternative_zheng_2024": "High" if CARD_INFO["protocol"] else "",
                             "png": stem + ".png"})
            print(OUTPUT / f"{stem}.png", CARD_INFO["risk"], flush=True)
    if not wanted:
        with (OUTPUT / "manifest.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(manifest[0]))
            writer.writeheader()
            writer.writerows(manifest)


ATTENTION = ["10.1021/acs.orglett.2c02187", "10.3390/biomedicines10040839",
             "10.1016/j.bioorg.2020.104397", "10.1016/j.heliyon.2019.e02518"]


def attention():
    """Single context with other-steps and protocol-level keywords: render both readings."""
    folder = OUTPUT / "case-requires-attention"
    folder.mkdir(parents=True, exist_ok=True)
    cases = {doi: (n, label, contexts) for n, (doi, label, contexts) in enumerate(
        accrual_cases(ROOT / "data/data_all.csv", ROOT / "results/chpt6-results.csv"), 1)}
    titles = {row["DOI"].strip().lower(): unescape(re.sub(r"<[^>]+>", "", row["Title"])).strip()
              for row in read_rows(DEFAULT_METADATA)}
    with TemporaryDirectory(prefix="accrual-cards-attention-") as directory:
        work = Path(directory)
        for doi in ATTENTION:
            number, label, contexts = cases[doi]
            for version, name in (("a", "version-a-medium"), ("b", "version-b-negligible")):
                (work / "card.tex").write_text(card_tex(doi, label, titles[doi], contexts, version),
                                               encoding="utf-8")
                result = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "card.tex"],
                                        cwd=work, capture_output=True, text=True)
                if result.returncode:
                    raise RuntimeError(f"LaTeX failed for {doi}\n{result.stdout[-3000:]}")
                stem = f"{number:03d}_" + re.sub(r"[^a-z0-9.-]+", "_", doi) + "_" + name
                subprocess.run(["pdftoppm", "-png", "-singlefile", "-r", "200",
                                str(work / "card.pdf"), str(folder / stem)], check=True)
                print(folder / f"{stem}.png", CARD_INFO["risk"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--attention"]:
        attention()
    else:
        main(sys.argv[1:])
