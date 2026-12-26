"""Offline evaluation only. No provider or automatic downloads."""

import ast
import csv
import random
import sys
import unicodedata
from pathlib import Path

from . import xlit
from .multilingual import PROTECTED
from .routing import TESTED, process


def normalized(value):
    return unicodedata.normalize("NFC", value.lower()) if value else ""


def evaluate(root):
    for lang in TESTED:
        rows = [
            line.split("\t")[:2]
            for line in (root / f"{lang}.translit.sampled.test.tsv")
            .read_text(encoding="utf8")
            .splitlines()
            if line.count("\t") >= 1
        ]
        dev = {p[0] for p in random.Random(781).sample(rows, 50)}
        pairs = random.Random(4026).sample([p for p in rows if p[0] not in dev], 50)
        for reverse in (0, 1):
            predictions = [
                normalized(xlit.propose(p[1 - reverse], lang, reverse)) for p in pairs
            ]
            repeat = [
                normalized(xlit.propose(p[1 - reverse], lang, reverse))
                for p in pairs[:5]
            ]
            gold = [normalized(p[reverse]) for p in pairs]
            negatives = [
                (y, gold[i - 1])
                for i, y in enumerate(predictions)
                if gold[i] != gold[i - 1]
            ]
            print(
                lang,
                reverse,
                sum(y == t for y, t in zip(predictions, gold)),
                predictions.count(""),
                sum(y == t for y, t in negatives),
                len(negatives),
                sum(y != t for y, t in zip(repeat, predictions)),
                flush=True,
            )
    with (root / "lid.csv").open(encoding="utf-8-sig") as f:
        count = english = preserved = unresolved = total = 0
        for i, row in enumerate(csv.reader(f)):
            if i <= 1000 or len(row[0]) > 80 or "@" in row[0] or "http" in row[0]:
                continue
            try:
                tags = ast.literal_eval(row[2])
            except (ValueError, SyntaxError):
                continue
            if not tags or not isinstance(tags[0], dict):
                continue
            en = [
                t["key"]
                for t in tags
                if t["value"] == "en" and t["key"].isascii() and t["key"].isalpha()
            ]
            if not en or not any(t["value"] == "hi" for t in tags):
                continue
            spans = process(row[0], "hi-IN", PROTECTED, xlit.propose)
            total += len(spans)
            unresolved += sum(t["ambiguous"] for t in spans)
            english += len(en)
            preserved += sum(w in [t["original"] for t in spans] for w in en)
            count += 1
            if count == 30:
                break
    print(
        "LID rows, retained, English, ambiguous, spans",
        count,
        preserved,
        english,
        unresolved,
        total,
    )


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]))
