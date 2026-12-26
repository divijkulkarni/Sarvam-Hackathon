"""Local evaluator validation. Labels never participate in transcript scoring."""

import argparse
import json
import time
import unicodedata
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from rapidfuzz.distance import Levenshtein

from . import validation, xlit
from .metrics import normalize
from .provider import LANG
from .routing import CONTEXT, VERSION

DOCS = Path(__file__).resolve().parents[1] / "docs"
Token = Annotated[str, Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$")]
Label = Annotated[str, Field(min_length=1, max_length=80, pattern=r"\S")]
Partition = Literal[
    "development", "regression", "independent", "human-adjudicated", "real-speech"
]
TRAIN = {"development", "regression"}


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_max_length=500)

    @model_validator(mode="after")
    def safe_text(self):
        for value in self.model_dump().values():
            for text in value if isinstance(value, list) else [value]:
                if isinstance(text, str) and any(
                    unicodedata.category(c) in {"Cs", "Cc"} and c not in "\n\t\r"
                    for c in text
                ):
                    raise ValueError("Invalid text")
        return self


class Sample(Record):
    id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    language: Token
    script: Label
    codeSwitching: bool
    category: Label
    source: Label
    provenance: Literal["synthetic", "external", "recording"]
    rights: Literal["pending", "consented", "licensed", "authored"]
    partition: Partition
    reference: str
    hypothesis: str
    annotation: Literal["pending", "authored", "reviewed", "adjudicated"]
    relationship: Literal["equivalent", "different", "review"] | None = None
    expectedCritical: list[Label] | None = Field(None, max_length=20)
    reviewer: Token | None = None
    confidence: Literal["low", "medium", "high"] | None = None
    adjudicator: Token | None = None
    notes: str = ""

    @model_validator(mode="after")
    def consistent(self):
        if self.language not in LANG or not self.reference.strip():
            raise ValueError("Check language and reference")
        if self.provenance == "recording" and self.rights != "consented":
            raise ValueError("Recording consent required")
        if self.partition == "real-speech" and self.provenance != "recording":
            raise ValueError("Real speech requires a recording")
        if self.rights == "authored" and self.provenance != "synthetic":
            raise ValueError("Check source rights")
        if self.partition not in TRAIN and self.provenance == "synthetic":
            raise ValueError("Keep authored examples in development or regression")
        if self.annotation == "pending":
            if any(
                v is not None
                for v in (
                    self.relationship,
                    self.expectedCritical,
                    self.reviewer,
                    self.confidence,
                    self.adjudicator,
                )
            ):
                raise ValueError("Pending cases must be blind")
            return self
        if not self.relationship or self.rights == "pending":
            raise ValueError("Missing label or permission")
        if self.annotation == "authored":
            if self.partition not in TRAIN or self.reviewer or self.confidence:
                raise ValueError("Authored label in evaluation split")
        elif not (self.reviewer and self.confidence):
            raise ValueError("Missing review record")
        if self.partition == "human-adjudicated" and self.annotation != "adjudicated":
            raise ValueError("Adjudication required")
        if self.annotation == "adjudicated":
            if (
                not self.adjudicator
                or self.adjudicator.casefold() == self.reviewer.casefold()
            ):
                raise ValueError("Separate adjudicator required")
        elif self.adjudicator:
            raise ValueError("Unexpected adjudicator")
        if self.relationship == "equivalent" and self.expectedCritical:
            raise ValueError("Contradictory labels")
        if len(set(self.expectedCritical or [])) != len(self.expectedCritical or []):
            raise ValueError("Repeated critical label")
        return self


def key(text):
    return normalize(text) or unicodedata.normalize("NFC", text).strip().casefold()


def fingerprint(data):
    return sha256(
        json.dumps(
            data, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
    ).hexdigest()


def similar(a, b):
    return a == b or (
        min(len(a), len(b)) >= 10 and Levenshtein.normalized_similarity(a, b) >= 0.9
    )


class Study(Record):
    schema_id: Literal[2] = Field(alias="schema")
    version: Token
    cases: list[Sample] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def integrity(self):
        if sum(len(c.reference) + len(c.hypothesis) for c in self.cases) > 20000:
            raise ValueError("Batch exceeds text limit")
        ids, pairs, prior = set(), set(), []
        for c in self.cases:
            a, b = key(c.reference), key(c.hypothesis)
            pair = (a, b)
            if c.id in ids or pair in pairs:
                raise ValueError("Duplicate ID or normalized pair")
            ids.add(c.id)
            pairs.add(pair)
            for partition, x, y in prior:
                if (c.partition != partition or c.partition not in TRAIN) and (
                    similar(a, x) or (b and similar(a, y) and similar(b, x))
                ):
                    raise ValueError("Potential partition leakage")
            prior.append((c.partition, a, b))
        if any(c.partition not in TRAIN for c in self.cases):
            for name in ("v8-fixtures.json", "v9-development.json"):
                known = json.loads((DOCS / name).read_bytes())["cases"]
                for p, x, y in prior:
                    if p not in TRAIN and any(
                        similar(x, key(k["reference"]))
                        or (
                            y
                            and similar(x, key(k["hypothesis"]))
                            and similar(y, key(k["reference"]))
                        )
                        for k in known
                    ):
                        raise ValueError("Overlap with published development material")
        return self

    def digest(self):
        data = self.model_dump(by_alias=True)
        data["cases"].sort(key=lambda c: c["id"])
        return fingerprint(data)


def rate(n, d):
    return {"n": n, "d": d, "value": n / d if d else None}


def quality(rows):
    labeled = [r for r in rows if r["relationship"] in {"equivalent", "different"}]

    def count(target, decision):
        return sum(
            r["relationship"] == target and r["decision"] == decision for r in labeled
        )

    ta, fr, pa = [count("equivalent", d) for d in ("accept", "reject", "abstain")]
    fa, tr, na = [count("different", d) for d in ("accept", "reject", "abstain")]
    decided = ta + fr + fa + tr
    audited = [r for r in rows if r["expectedCritical"] is not None]
    hits = pred = truth = 0
    for r in audited:
        expected, detected = set(r["expectedCritical"]), set(r["flags"])
        hits += len(expected & detected)
        pred += len(detected)
        truth += len(expected)

    # Per-row macro averages. Keep policy-specific WER on profile groups only.
    def macro(name):
        values = [r[name] for r in rows if r.get(name) is not None]
        return rate(sum(values), len(values))

    return dict(
        macro={
            k: macro(k)
            for k in ("strictWer", "strictCer", "normalizedWer", "normalizedCer")
        },
        samples=len(rows),
        labeled=len(labeled),
        criticalAudited=len(audited),
        trueAcceptance=ta,
        falseAcceptance=fa,
        trueRejection=tr,
        falseRejection=fr,
        abstentions=pa + na,
        positiveAbstentions=pa,
        negativeAbstentions=na,
        abstentionRate=rate(pa + na, len(labeled)),
        coverage=rate(decided, len(labeled)),
        acceptancePrecision=rate(ta, ta + fa),
        acceptanceRecall=rate(ta, ta + fr + pa),
        falseAcceptanceRate=rate(fa, tr + fa + na),
        falseRejectionRate=rate(fr, ta + fr + pa),
        selectiveAccuracy=rate(ta + tr, decided),
        criticalPrecision=rate(hits, pred),
        criticalRecall=rate(hits, truth),
    )


def evaluate(c):
    # Score without the answer key, then join annotation metadata.
    case = validation.Case(
        id=c.id,
        language=c.language,
        reference=c.reference,
        hypothesis=c.hypothesis,
        category=c.category,
        source=c.source,
        partition="development",
        validation=c.provenance,
        relationship="review",
    )
    row = validation.evaluate(case, review=True)
    for k in ("expectedErrors", "protectedOK", "absoluteWerDeviation", "validation"):
        row.pop(k)
    row.update(
        c.model_dump(
            exclude={"reviewer", "adjudicator", "notes", "reference", "hypothesis"}
        )
    )
    row["decision"] = (
        "abstain"
        if row["errors"] is None
        or row["unresolved"]
        or row["modelFailure"]
        or (row["errors"] == 0 and row["flags"])
        else "reject"
        if row["errors"]
        else "accept"
    )
    return row


def report(data):
    start = time.perf_counter()
    rows = [evaluate(c) for c in data.cases]
    groups = []
    for dim in ("partition", "language", "category", "script", "annotation", "profile"):
        split = defaultdict(list)
        for r in rows:
            split[(r["partition"], r[dim])].append(r)
        for (partition, value), items in sorted(split.items()):
            group = dict(
                partition=partition, dimension=dim, value=value, **quality(items)
            )
            if dim == "profile":
                for metric in ("wer", "projectedCer"):
                    values = [r[metric] for r in items if r[metric] is not None]
                    group["macro"][metric] = rate(sum(values), len(values))
            groups.append(group)
    return dict(
        schema=2,
        definition="selective-1",
        datasetVersion=data.version,
        fingerprint=data.digest(),
        policy=VERSION,
        context=CONTEXT,
        model=xlit.REVISION,
        runtime=xlit.RUNTIME,
        installed=xlit.ready(),
        evaluated=len(rows),
        skipped=0,
        unscored=sum(r["errors"] is None for r in rows),
        requests=0,
        estimatedINR=0,
        ms=round((time.perf_counter() - start) * 1000, 2),
        limitations=[
            "Declared labels and provenance are unverified.",
            "Experimental proposals do not establish equivalence.",
            "No provider recognition measured.",
        ],
        rows=rows,
        groups=groups,
    )


def comparable(a, b):
    fields = (
        "schema",
        "definition",
        "fingerprint",
        "datasetVersion",
        "model",
        "runtime",
        "installed",
    )
    return all(k in a and a[k] == b.get(k) for k in fields) and all(
        not r["modelFailure"] for report in (a, b) for r in report["rows"]
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("manifest", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--compare", type=Path)
    args = p.parse_args()
    if args.manifest.stat().st_size > 12100000:
        p.error("Manifest too large")
    try:
        data = Study.model_validate_json(args.manifest.read_bytes())
    except ValueError:
        p.error("Invalid manifest or partition overlap")
    result = report(data)
    if args.compare:
        old = json.loads(args.compare.read_bytes())
        if not comparable(result, old):
            p.error("Incompatible dataset, metric definition or model")
        previous = {r["id"]: r for r in old["rows"]}
        result["comparison"] = dict(
            policy=old["policy"],
            context=old["context"],
            changed=[
                r["id"]
                for r in result["rows"]
                if any(
                    r[k] != previous[r["id"]][k]
                    for k in (
                        "strictWer",
                        "strictCer",
                        "normalizedWer",
                        "normalizedCer",
                        "wer",
                        "projectedCer",
                        "decision",
                        "flags",
                    )
                )
            ],
        )
    with args.output.open("x", encoding="utf8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
