"""Versioned, local text validation. No service calls or transcript persistence."""

import argparse
import json
import time
from collections import defaultdict
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from . import xlit
from .metrics import normalize, score
from .multilingual import VERSION, analyze
from .provider import LANG


class Case(BaseModel):
    model_config = ConfigDict(extra="forbid", str_max_length=500)
    id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    language: str
    category: str
    reference: str = Field(min_length=1)
    hypothesis: str
    relationship: Literal["equivalent", "different", "review"]
    expectedErrors: int | None = Field(None, ge=0)
    expectedCritical: list[str] = Field(default_factory=list, max_length=20)
    critical: str = ""
    source: str
    validation: str
    partition: Literal["development", "held-out"]

    @model_validator(mode="after")
    def validate_case(self):
        if self.language not in LANG or not self.reference.strip():
            raise ValueError("Invalid case")
        if self.relationship == "equivalent" and self.expectedErrors not in (None, 0):
            raise ValueError("Invalid target")
        return self


class Fixtures(BaseModel):
    schema_id: Literal[1] = Field(alias="schema")
    cases: list[Case] = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def unique(self):
        if len({c.id for c in self.cases}) != len(self.cases):
            raise ValueError("Duplicate case IDs")
        return self


def evaluate(c, *, review=False):
    start = time.perf_counter()
    a, b = c.reference, c.hypothesis
    d = analyze(a, b, c.critical, c.language, diagnostics=True)
    diag = d.get("diagnostic") or {}
    exp = diag.get("score")
    lex = score(d["enhancedRef"], d["enhancedText"]) if d["available"] else None
    metric = exp or lex or {}
    words = metric.get("referenceWords", metric.get("words"))
    errors = metric.get("errors")
    flags = sorted({f["kind"] for f in d["risks"]})
    expected = c.expectedErrors
    strict = score(a, b) or {}
    normalized = score(normalize(a), normalize(b)) or {}
    row = dict(
        id=c.id,
        language=c.language,
        category=c.category,
        partition=c.partition,
        source=c.source,
        validation=c.validation,
        relationship=c.relationship,
        expectedErrors=expected,
        expectedCritical=c.expectedCritical,
        profile="experimental" if exp else "enhanced" if lex else "review",
        strictWer=strict.get("wer"),
        strictCer=strict.get("cer"),
        normalizedWer=normalized.get("wer"),
        normalizedCer=normalized.get("cer"),
        words=words,
        errors=errors,
        wer=metric.get("wer"),
        projectedCer=metric.get("projectedCer"),
        substitutions=metric.get("substitutions", metric.get("replace")),
        insertions=metric.get("insertions", metric.get("insert")),
        deletions=metric.get("deletions", metric.get("delete")),
        unresolved=metric.get("unresolvedWords", 0) if metric else None,
        flags=flags,
        protectedOK=set(c.expectedCritical) <= set(flags)
        if c.expectedCritical
        else None,
        absoluteWerDeviation=abs(errors - expected) / words
        if words and expected is not None
        else None,
        ms=round((time.perf_counter() - start) * 1000, 2),
    )

    if review:
        row.update(
            warnings=d["warnings"],
            reasons=diag.get("reasons", []),
            modelFailure=bool(diag and not diag["modelReady"]),
            spans=[
                dict(
                    result=col["result"],
                    match=col["match"],
                    **{
                        side: [col[side]["start"], col[side]["end"]]
                        if col[side]
                        else None
                        for side in ("reference", "hypothesis")
                    },
                )
                for col in (diag.get("columns") or [])
                if "match" in col and col["result"] != "literal"
            ],
        )
    return row


def summary(rows):
    pos = [r for r in rows if r["relationship"] == "equivalent"]
    neg = [r for r in rows if r["relationship"] == "different"]

    def rate(n, d):
        return dict(n=n, d=d, value=n / d if d else None)

    p = [r for r in pos if r["words"]]
    q = [r for r in rows if r["protectedOK"] is not None]
    targeted = [r for r in neg if r["expectedErrors"] is not None]
    deviations = [
        r["absoluteWerDeviation"] for r in rows if r["absoluteWerDeviation"] is not None
    ]
    return dict(
        cases=len(rows),
        unscored=sum(r["errors"] is None for r in rows),
        equivalentAcceptance=rate(sum(r["errors"] == 0 for r in pos), len(pos)),
        negativeRejection=rate(sum(bool(r["errors"]) for r in neg), len(neg)),
        falseEquivalence=rate(sum(r["errors"] == 0 for r in neg), len(neg)),
        falseSubstitution=rate(
            sum(r["substitutions"] for r in p), sum(r["words"] for r in p)
        ),
        errorPreservation=rate(
            sum(r["errors"] == r["expectedErrors"] for r in targeted),
            len(targeted),
        ),
        protected=rate(sum(r["protectedOK"] for r in q), len(q)),
        unresolved=rate(
            sum(r["unresolved"] or 0 for r in rows), sum(r["words"] or 0 for r in rows)
        ),
        meanAbsoluteDeviation=rate(sum(deviations), len(deviations)),
    )


def report(rows):
    groups = defaultdict(list)
    for r in rows:
        for k in ("partition", "category", "language", "profile"):
            groups[r["partition"] + "/" + k + "/" + r[k]].append(r)
    return dict(
        schema=1,
        policy=VERSION,
        model=xlit.REVISION,
        installed=xlit.ready(),
        paidRequests=0,
        groups={k: summary(g) for k, g in groups.items()},
        rows=rows,
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("fixtures", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    data = Fixtures.model_validate_json(args.fixtures.read_bytes())
    rows = [evaluate(c) for c in data.cases]
    args.output.write_text(
        json.dumps(report(rows), ensure_ascii=False, indent=1), encoding="utf8"
    )
    print(VERSION, len(rows), "cases")


if __name__ == "__main__":
    main()
