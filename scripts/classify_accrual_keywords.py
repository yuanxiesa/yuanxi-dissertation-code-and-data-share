"""Classify the citation contexts on the initial Chapter 7 accrual cards."""

from collections import Counter, defaultdict
import json

from generate_accrual_cards import accrual_cases
from generate_assessment_cards import ROOT, read_rows
from generate_keyword_assessment_cards import ELEVATING, REDUCING


CLASSES = {
    (True, False): "Risk-elevating only",
    (False, True): "Risk-reducing only",
    (True, True): "Both",
    (False, False): "No hit",
}


def main():
    cases = list(accrual_cases(ROOT / "data/data_all.csv", ROOT / "results/chpt6-results.csv"))
    manifest = read_rows(ROOT / "output/accrual-assessment-cards/manifest.csv")
    expected = [(doi, [context_id for context_id, _ in contexts]) for doi, _, contexts in cases]
    actual = [(row["DOI"], row["context_ids"].split()) for row in manifest]
    if expected != actual:
        raise ValueError("Accrual cases and card manifest disagree on DOIs or context IDs")

    totals = Counter()
    combinations = defaultdict(list)
    for (doi, citation, contexts), card in zip(cases, manifest):
        classified = []
        for context_id, sentence in contexts:
            elevating = ELEVATING.findall(sentence)
            reducing = REDUCING.findall(sentence)
            category = CLASSES[bool(elevating), bool(reducing)]
            totals[category] += 1
            classified.append({
                "context_id": context_id,
                "class": category,
                "risk_elevating_hits": elevating,
                "risk_reducing_hits": reducing,
            })
        counts = Counter(context["class"] for context in classified)
        combination = tuple(counts[category] for category in CLASSES.values())
        combinations[combination].append({
            "doi": doi,
            "citation": citation,
            "card": card["png"],
            "contexts": classified,
        })

    presence = Counter()
    for combination, publications in combinations.items():
        classes_present = tuple(category for category, count in zip(CLASSES.values(), combination) if count)
        presence[classes_present] += len(publications)

    report = {
        "publication_count": len(cases),
        "context_count": sum(totals.values()),
        "context_class_counts": dict(totals),
        "combinations_by_class_presence": [
            {"classes_present": classes, "publication_count": count}
            for classes, count in sorted(presence.items(), key=lambda item: (-item[1], item[0]))
        ],
        "combinations": [
            {
                "context_class_counts": dict(zip(CLASSES.values(), combination)),
                "publication_count": len(publications),
                "publications": publications,
            }
            for combination, publications in sorted(
                combinations.items(), key=lambda group: (-len(group[1]), group[0])
            )
        ],
    }
    path = ROOT / "results/chpt7-accrual-keyword-patterns.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
