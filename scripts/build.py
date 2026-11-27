#!/usr/bin/env python3
"""Build wordle-fr.json, the French word lists of Sibylle's Wordle, from Lexique 3.83.

    python3 scripts/build.py --exclude /path/to/exclusions.json

Lexique383.tsv is read from --lexique, and downloaded from lexique.org when that file is missing.
--exclude names a JSON object, kept outside this repository, that maps each word removed by hand
to "answer" (never the word of the day, still accepted as a guess) or "all" (refused everywhere).
Without it, the words removed by hand come back into the lists.
"""

import argparse
import csv
import json
import sys
import unicodedata
import urllib.request
from pathlib import Path

LEXIQUE_URL = "https://www.lexique.org/databases/Lexique383/Lexique383.tsv"
ROOT = Path(__file__).resolve().parent.parent

# Frequency bands of the answers, per million words, from the most common to the rarest.
BANDS = [(50, None), (20, 50), (10, 20), (5, 10), (2, 5), (1, 2)]
KINDS = {"NOM": "noun", "ADJ": "adjective"}


def five(text: str) -> str | None:
    """The word as a player types it (lower case, no accents, œ and æ spelt out), if it has
    exactly five letters; else None. Capitalised forms (names) are left out."""
    word = text.strip().replace("œ", "oe").replace("Œ", "OE").replace("æ", "ae").replace("Æ", "AE")
    word = "".join(c for c in unicodedata.normalize("NFKD", word) if not unicodedata.combining(c))
    return word if len(word) == 5 and word.isascii() and word.isalpha() and word.islower() else None


def frequency(row: dict[str, str]) -> float:
    """Occurrences per million words: the higher of the film-subtitle and book counts."""
    return max(float(row["freqfilms2"] or 0), float(row["freqlivres"] or 0))


def band_id(low: int, high: int | None) -> str:
    return f"{low}+" if high is None else f"{low}-{high}"


def build(lexique: Path, exclude: dict[str, str]) -> dict:
    guesses: set[str] = set()
    answers: dict[str, dict] = {}
    with open(lexique, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            word = five(row["ortho"])
            if not word:
                continue
            guesses.add(word)
            # Answers: nouns and adjectives in their base form (the lemma).
            if row["cgram"] in KINDS and row["islem"] == "1":
                freq = frequency(row)
                entry = answers.setdefault(word, {"spelling": row["ortho"], "freq": 0.0, "kind": set(), "best": -1.0})
                entry["kind"].add(KINDS[row["cgram"]])
                entry["freq"] = max(entry["freq"], freq)
                if freq > entry["best"]:
                    entry["spelling"], entry["best"] = row["ortho"], freq

    guesses -= {word for word, level in exclude.items() if level == "all"}
    bands = []
    for low, high in BANDS:
        words = [
            {
                "word": word,
                "spelling": entry["spelling"],
                "freq": round(entry["freq"], 2),
                "kind": [k for k in ("noun", "adjective") if k in entry["kind"]],
            }
            for word, entry in sorted(answers.items())
            if word not in exclude and entry["freq"] >= low and (high is None or entry["freq"] < high)
        ]
        bands.append({"id": band_id(low, high), "min": low, "max": high, "count": len(words), "words": words})

    return {
        "name": "Mots du Wordle de Sibylle",
        "source": {
            "name": "Lexique 3.83",
            "authors": "Boris New, Christophe Pallier et al.",
            "url": "http://www.lexique.org",
            "licence": "CC BY-SA 4.0",
            "licence_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        },
        "changes": (
            "Formes de 5 lettres seulement, en minuscules, sans accents, œ et æ écrits oe et ae. "
            "Réponses : noms et adjectifs à leur forme de base, au moins 1 occurrence par million de mots. "
            "Mots injurieux, vulgaires, sexuels, sensibles, anglais, espagnols et italiens retirés à la main."
        ),
        "frequency": (
            "Occurrences par million de mots : la plus haute des fréquences de Lexique "
            "dans les sous-titres de films (freqfilms2) et dans les livres (freqlivres)."
        ),
        "answers": bands,
        "guesses": sorted(guesses),
    }


def write(data: dict, path: Path) -> None:
    """JSON with one answer per line and twelve guesses per line, so that diffs stay readable."""
    dumps = lambda v: json.dumps(v, ensure_ascii=False, separators=(", ", ": "))
    lines = ["{"]
    for key, value in data.items():
        if key not in ("answers", "guesses"):
            lines.append(f"  {dumps(key)}: {dumps(value)},")
    lines.append('  "answers": [')
    for i, band in enumerate(data["answers"]):
        meta = ", ".join(f"{dumps(k)}: {dumps(v)}" for k, v in band.items() if k != "words")
        lines.append(f'    {{{meta}, "words": [')
        lines.append(",\n".join(f"      {dumps(w)}" for w in band["words"]))
        lines.append("    ]}" + ("," if i < len(data["answers"]) - 1 else ""))
    lines.append("  ],")
    lines.append('  "guesses": [')
    words = data["guesses"]
    rows = [", ".join(dumps(w) for w in words[i : i + 12]) for i in range(0, len(words), 12)]
    lines.append(",\n".join(f"    {r}" for r in rows))
    lines.append("  ]")
    lines.append("}")
    text = "\n".join(lines) + "\n"
    json.loads(text)  # fail loudly rather than write a broken file
    path.write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lexique", type=Path, default=ROOT / "Lexique383.tsv", help="Lexique 3.83 TSV file")
    parser.add_argument("--exclude", type=Path, help='JSON object: word -> "answer" or "all"')
    parser.add_argument("--out", type=Path, default=ROOT / "wordle-fr.json", help="file to write")
    args = parser.parse_args()

    if not args.lexique.exists():
        print(f"Downloading {LEXIQUE_URL}", file=sys.stderr)
        urllib.request.urlretrieve(LEXIQUE_URL, args.lexique)
    exclude: dict[str, str] = {}
    if args.exclude:
        exclude = json.loads(args.exclude.read_text(encoding="utf-8"))
        bad = {w: v for w, v in exclude.items() if v not in ("answer", "all")}
        if bad:
            sys.exit(f"--exclude: each value must be \"answer\" or \"all\", not {bad}")
    else:
        print("No --exclude file: the words removed by hand stay in the lists.", file=sys.stderr)

    data = build(args.lexique, exclude)
    write(data, args.out)
    total = 0
    for band in data["answers"]:
        total += band["count"]
        print(f'{band["id"]:>6}: {band["count"]:5} answers ({total} from 50+ down to here)')
    print(f"guesses: {len(data['guesses'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
