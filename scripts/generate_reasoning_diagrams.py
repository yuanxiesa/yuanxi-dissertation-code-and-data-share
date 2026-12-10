"""Render the current defeasible reasoning diagrams from their TikZ sources."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SOURCES = Path(__file__).resolve().parent / "diagram-sources"
OUTPUT = ROOT / "output" / "defeasible-reasoning-v1"
DIAGRAMS = (
    "awareness",
    "introduction-only",
    "review",
    "chapter-7-boltzmann",
    "chapter-7-protocol-level",
    "chapter-7-scoped-to-other-steps",
)


def double_inferences(contents):
    contents = re.sub(
        r"(flow/\.style=\{[^\n]+?line width=[\d.]+pt)(\})",
        r"\1\2,\n    inference/.style={flow,line width=.65pt,double=white,double distance=1.5pt}",
        contents,
        count=1,
    )
    return contents.replace(r"\draw[flow]", r"\draw[inference]").replace("r_{1a}", "r_{1}")


def show_source_unreliability(contents):
    """Mark the additional premise at each inference to propagation."""
    return re.sub(
        r"(?P<label>\{\$r_\{2b\}\(y,(?P<source>[xz])\)\$\})",
        lambda match: (
            r"{\shortstack{" + match["label"][1:-1] + r"\\[2pt]"
            + rf"{{\footnotesize requires $\mathrm{{U}}({match['source']})$}}"
            + "}}"
        ),
        contents,
    )


def render_composites(output_dir, *, double_arrows=False, source_unreliability=False):
    names = (
        "interaction-averaging-and-other-steps",
        "interaction-protocol-and-averaging",
        "interaction-protocol-and-other-steps",
        "interaction-introduction-only-and-averaging",
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="reasoning-interactions-") as directory:
        work = Path(directory)
        source = SOURCES / "chapter-7-interactions.tex"
        if double_arrows or source_unreliability:
            contents = source.read_text(encoding="utf-8")
            if double_arrows:
                contents = double_inferences(contents)
            if source_unreliability:
                contents = show_source_unreliability(contents)
            source = work / source.name
            source.write_text(contents, encoding="utf-8")
        result = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", str(source)],
            cwd=work, capture_output=True, text=True,
        )
        if result.returncode:
            raise RuntimeError(f"Could not render interactions:\n{result.stdout[-4000:]}")
        pdf = work / f"{source.stem}.pdf"
        for page, name in enumerate(names, 1):
            output = output_dir / name
            subprocess.run(
                ["pdftoppm", "-f", str(page), "-l", str(page), "-png", "-singlefile",
                 "-r", "300", str(pdf), str(output)], check=True,
            )
            print(output.with_suffix(".png"))


V5_SOURCES = {
    # output name: TikZ source (occurrence-indexed: Cite(y,x,c), r_1/r_2/r_5 per occurrence)
    "boltzmann": "chapter-7-averaging-citation-scope-v5",
    "protocol-level-citation": "chapter-7-protocol-level-v5",
    "scoped-to-other-steps": "chapter-7-scoped-to-other-steps-v5",
    "rules-of-accrual": "chapter-7-rules-of-accrual-v5",
    "background-citation": "chapter-7-background-citation-v5",
    "awareness": "awareness-v5",
    "citation-to-propagation": "citation-to-propagation-v5",
    "citation-use-propagation": "citation-use-propagation-v5",
    "introduction-only": "introduction-only-v5",
    "review": "review-v5",
}
V5_RESOLUTION = {"citation-use-propagation": "300", "introduction-only": "200", "review": "200"}
V5_RENUMBERED = {}
V5_UNCHANGED = ()


def renumber_rules(contents):
    """Rename r_{2a} to r_2 and r_{2b} to r_3, freeing r_4 for scope => Use."""
    return contents.replace("r_{2a}", "r_2").replace("r_{2b}", "r_3")


def render_v5():
    """Render v5: CitationScopedTo(y,x,c,w) and CitationScopedToOther(y,x,c,w).

    Rules: r_2 (formerly r_{2a}), r_3 (formerly r_{2b}), r_4 scope => Use.
    v4 figures that show r_{2a}/r_{2b} are re-rendered with the new names;
    figures whose notation does not change are copied from v4.
    """
    output_dir = OUTPUT.with_name("defeasible-reasoning-v5")
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="reasoning-diagrams-v5-") as directory:
        work = Path(directory)
        jobs = [(name, SOURCES / f"{stem}.tex", V5_RESOLUTION.get(name, "220"))
                for name, stem in V5_SOURCES.items()]
        for name, (stem, resolution) in V5_RENUMBERED.items():
            source = work / f"{stem}.tex"
            source.write_text(renumber_rules((SOURCES / f"{stem}.tex").read_text(encoding="utf-8")),
                              encoding="utf-8")
            jobs.append((name, source, resolution))
        for name, source, resolution in jobs:
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", str(source)],
                cwd=work, capture_output=True, text=True,
            )
            if result.returncode:
                raise RuntimeError(f"Could not render {source.stem}:\n{result.stdout[-4000:]}")
            subprocess.run(
                ["pdftoppm", "-png", "-singlefile", "-r", resolution,
                 str(work / f"{source.stem}.pdf"), str(output_dir / name)],
                check=True,
            )
            print(output_dir / f"{name}.png")
    v4_dir = OUTPUT.with_name("defeasible-reasoning-v4")
    for name in V5_UNCHANGED:
        shutil.copy2(v4_dir / f"{name}.png", output_dir / f"{name}.png")
        print(output_dir / f"{name}.png", "(copied from v4)")


V6_CHAPTER_6 = ("awareness", "citation-to-propagation", "citation-use-propagation",
                "introduction-only", "review")
V6_CHAPTER_7 = ("boltzmann", "protocol-level-citation", "scoped-to-other-steps",
                "rules-of-accrual", "background-citation", "citation-use-propagation")


def render_v6():
    """Render v6: Chapter 6 publication-level, Chapter 7 occurrence-level.

    chapter-6/: Cite(y,x), r_1(y,x), r_2(y,x), u_1-u_3(y,x) (*-chapter-6.tex).
    chapter-7/: v5 sources, Cite(y,x,c); only figures Chapter 7 uses (r_1 stays
    publication-level, so awareness and citation-to-propagation are Chapter 6 only).
    """
    output_dir = OUTPUT.with_name("defeasible-reasoning-v6")
    jobs = [("chapter-6", name, f"{name}-chapter-6") for name in V6_CHAPTER_6]
    jobs += [("chapter-7", name, V5_SOURCES[name]) for name in V6_CHAPTER_7]
    with tempfile.TemporaryDirectory(prefix="reasoning-diagrams-v6-") as directory:
        work = Path(directory)
        for chapter, name, stem in jobs:
            target = output_dir / chapter
            target.mkdir(parents=True, exist_ok=True)
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", str(SOURCES / f"{stem}.tex")],
                cwd=work, capture_output=True, text=True,
            )
            if result.returncode:
                raise RuntimeError(f"Could not render {stem}:\n{result.stdout[-4000:]}")
            subprocess.run(
                ["pdftoppm", "-png", "-singlefile", "-r", V5_RESOLUTION.get(name, "220"),
                 str(work / f"{stem}.pdf"), str(target / name)],
                check=True,
            )
            print(target / f"{name}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alt", action="store_true", help="Render alternate diagrams without rule summaries")
    parser.add_argument("--composites", action="store_true", help="Render Chapter 7 interaction diagrams")
    versions = parser.add_mutually_exclusive_group()
    versions.add_argument("--v3", action="store_true", help="Render alternate diagrams with double inference arrows")
    versions.add_argument("--v4", action="store_true", help="Render diagrams with explicit source unreliability")
    versions.add_argument("--v5", action="store_true", help="Render diagrams with occurrence-indexed citation scope")
    versions.add_argument("--v6", action="store_true",
                          help="Render Chapter 6 (publication-level) and Chapter 7 (occurrence-level) diagrams")
    args = parser.parse_args()
    if args.v6:
        render_v6()
        return
    if args.v5:
        render_v5()
        return
    double_arrows = args.v3 or args.v4
    alternate = args.alt or double_arrows
    version = 4 if args.v4 else 3 if args.v3 else 2 if alternate or args.composites else 1
    output_dir = OUTPUT.with_name(f"defeasible-reasoning-v{version}")
    if args.composites:
        render_composites(output_dir, double_arrows=double_arrows, source_unreliability=args.v4)
        return
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="reasoning-diagrams-") as directory:
        work = Path(directory)
        diagrams = DIAGRAMS
        if double_arrows:
            diagrams += ("chapter-7-background-citation",)
        if args.v4:
            diagrams += ("chapter-7-python-script",)
        for name in diagrams:
            source = SOURCES / f"{name}.tex"
            if args.v4 and name in (
                "awareness", "review", "introduction-only",
                "chapter-7-scoped-to-other-steps", "chapter-7-background-citation",
            ):
                source = SOURCES / f"{name}-v4.tex"
            elif args.v4 and name == "chapter-7-boltzmann":
                source = SOURCES / "chapter-7-averaging-citation-scope.tex"
            elif double_arrows and name == "chapter-7-boltzmann":
                source = SOURCES / "chapter-7-boltzmann-v3.tex"
            standalone = source.stem.endswith("-v4") or source.stem in (
                "chapter-7-boltzmann-v3", "chapter-7-background-citation",
                "chapter-7-python-script", "chapter-7-averaging-citation-scope",
            )
            if alternate and not standalone:
                contents, removed = re.subn(
                    r"^\\node\[rules\].*?;\n", "", source.read_text(encoding="utf-8"),
                    flags=re.MULTILINE | re.DOTALL,
                )
                if removed != 1:
                    raise ValueError(f"Expected one rule summary in {source}, found {removed}")
                source = work / source.name
                contents = contents.replace(r"\draw[flow,attackred,dashed]", r"\draw[flow,attackred]")
                if double_arrows:
                    contents = double_inferences(contents)
                source.write_text(contents, encoding="utf-8")
            if args.v4 and name not in ("review", "introduction-only", "chapter-7-background-citation"):
                contents = show_source_unreliability(source.read_text(encoding="utf-8"))
                source = work / source.name
                source.write_text(contents, encoding="utf-8")
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                 str(source)],
                cwd=work,
                capture_output=True,
                text=True,
            )
            if result.returncode:
                raise RuntimeError(f"Could not render {name}:\n{result.stdout[-4000:]}")
            filename = "protocol-level-citation" if name == "chapter-7-protocol-level" else name.removeprefix("chapter-7-")
            output = output_dir / filename
            resolution = "220" if name.startswith("chapter-7-") else "200"
            subprocess.run(
                ["pdftoppm", "-png", "-singlefile", "-r", resolution,
                 str(work / f"{source.stem}.pdf"), str(output)],
                check=True,
            )
            print(output.with_suffix(".png"))


if __name__ == "__main__":
    main()
