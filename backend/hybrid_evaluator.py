"""Assisted review only. Providers can never write to a score or clear a flag."""

import unicodedata
from decimal import Decimal
from time import perf_counter
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import (
    groq_reviewer,
    hybrid_fields,
    metrics,
    multilingual,
    sarvam_transliteration,
)
from .hybrid_cloud import cancel_event


class RequestPair(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    reference: str = Field(max_length=1000)
    hypothesis: str = Field(max_length=1000)
    language: Literal["hi-IN", "mr-IN"]
    sarvam: bool = False
    groq: bool = False

    @field_validator("reference", "hypothesis")
    @classmethod
    def valid(cls, s):
        if not s.strip() or any(unicodedata.category(c) == "Cs" for c in s):
            raise ValueError
        return s


def lexical(a, b):
    return dict(
        score=metrics.score(a, b),
        referenceWords=len(a.split()),
        referenceCharacters=len(a),
    )


def local(a, b, language):
    return dict(
        reference=a,
        hypothesis=b,
        language=language,
        strict=lexical(a, b),
        normalized=lexical(metrics.normalize(a), metrics.normalize(b)),
        protected=hybrid_fields.compare(a, b, language),
        v9=multilingual.analyze(a, b, language=language, diagnostics=True),
    )


def review_risks(v9, protected, terms=""):
    """Supply current local warnings without altering any frozen V9 fields."""
    sides = [protected[k] for k in ("reference", "hypothesis")]
    flags = protected["flags"]
    legacy = v9["risks"]
    replace = {"negation"}
    if any(x["time"] for x in sides):
        replace.add("time")
    # Retain V9-only evidence if no current parser recognized the numeric spans.
    if any(
        x["amounts"] or x["time"] or x["identifier"] or x["uncertain"] for x in sides
    ):
        replace.update(
            {
                "amount",
                "number",
                "missing amount",
                "unexpected amount",
                "currency",
                "amount order",
                "numeric expression",
            }
        )
    if any(x["time"] or any(v["unit"] for v in x["amounts"]) for x in sides):
        replace.add("quantity")
    marked = {t.strip().casefold() for t in terms.split(",") if t.strip()}
    risks = []
    for item in legacy:
        if item["kind"] in replace:
            continue
        if (
            item["kind"] == "marked phrase or unit"
            and item["term"] not in marked
            and item["term"] in {"am", "pm", "g", "kg", "mg", "ml", "km", "cm"}
            and "quantity" in replace
        ):
            continue
        risks.append(item)
    for k in flags:
        if any(r["kind"] == k for r in risks):
            continue
        key = k if k in sides[0] else "scope" if k == "negation scope" else "amounts"

        def display(side):
            if key == "amounts":
                return (
                    ", ".join(
                        (z["value"] + " " + (z["unit"] or "")).strip()
                        for z in side[key]
                    )
                    or "absent"
                )
            return ", ".join(map(str, side[key])) or "absent"

        # A literal value discrepancy is confirmed only when both parsers
        # independently extracted the same pair in the same currency.
        confirmed_amount = False
        if k == "number" and all(len(side["amounts"]) == 1 for side in sides):
            left, right = (side["amounts"][0] for side in sides)
            confirmed_amount = (
                left["unit"] == right["unit"]
                and left["unit"] in multilingual.CURRENCY.values()
                and any(
                    r["kind"] == "amount"
                    and r["status"] == "confirmed"
                    and r["term"] == "value"
                    and Decimal(r["expected"]) == Decimal(left["value"])
                    and Decimal(r["heard"]) == Decimal(right["value"])
                    for r in legacy
                )
            )
        risks.append(
            dict(
                category="protected",
                label="amount" if confirmed_amount else k,
                kind=k,
                term="local review",
                status="confirmed" if confirmed_amount else "review",
                expected=display(sides[0]),
                heard=display(sides[1]),
            )
        )
    warnings = [
        w
        for w in v9["warnings"]
        if not ("numeric expression" in w.lower() and "number" in replace)
    ]
    if any(x["uncertain"] for x in sides):
        warnings.append(
            "Ambiguous protected text. Check the originals before deciding."
        )
    if protected["precisionChanged"]:
        warnings.append(
            "Reported decimal precision differs. Review the original amounts."
        )
    return dict(risks=risks, warnings=warnings, reviewVersion="local-fields-3")


def fold(s):
    return unicodedata.normalize("NFC", s).casefold()


def combine(base, sides=None, advice=None):
    a, b = base["reference"], base["hypothesis"]
    diag = base["v9"]["diagnostic"] or {}
    fields = base["protected"]
    flags = fields["flags"]
    reasons = []
    support = []
    unavailable = []
    conflicts = []
    matches = []
    if a == b:
        support.append("literal")
    if diag and not diag["modelReady"]:
        unavailable.append("IndicXlit")
    if diag.get("proposed"):
        support.append(
            "IndicXlit partial"
            if diag.get("proposed", 0) + diag["literal"] < diag["total"]
            else "IndicXlit"
        )
    if fields["orthographicCandidates"]:
        support.append("orthographic candidate")
    if sides:
        for i, res in enumerate(sides):
            if res["status"] != "ok":
                if res["status"] != "no_letters":
                    unavailable.append(["Sarvam reference", "Sarvam hypothesis"][i])
                continue
            t = res["data"]["text"]
            if fold(t) == fold((b, a)[i]):
                matches.append(
                    ["reference to hypothesis", "hypothesis to reference"][i]
                )
            delta = hybrid_fields.compare((a, b)[i], t, base["language"])["flags"]
            if delta:
                reasons.append(
                    ["reference", "hypothesis"][i]
                    + " projection changed protected evidence: "
                    + ", ".join(delta)
                )
        if matches:
            support.append("Sarvam")
        if (
            all(r["status"] == "ok" for r in sides)
            and sides[0]["target"] == sides[1]["target"]
            and fold(sides[0]["data"]["text"]) == fold(sides[1]["data"]["text"])
            and a != b
        ):
            reasons.append("common projection collision")
    decision = None
    if advice:
        if advice["status"] != "ok":
            unavailable.append("Groq")
        else:
            decision = advice["data"]["decision"]
            if decision == "equivalent":
                support.append("Groq")
            if decision == "different" and (
                matches or "IndicXlit" in support or a == b
            ):
                conflicts.append("context differs from lexical evidence")
    if flags and any(k in support for k in ("Groq", "Sarvam", "IndicXlit")):
        conflicts.append("support despite protected discrepancy")
    if any(fields[k]["uncertain"] for k in ("reference", "hypothesis")):
        reasons.append("ambiguous protected span")
    if fields["precisionChanged"]:
        reasons.append("different reported precision")
    if review_risks(base["v9"], fields)["risks"]:
        reasons.append("inspect local review warnings")
    isolated = base["v9"]["scriptMismatch"] and min(len(a.split()), len(b.split())) <= 1
    if isolated:
        reasons.append("insufficient context for isolated cross-script token")
    agreement = [k for k in support if k in ("Groq", "Sarvam", "IndicXlit")]
    if a == b:
        verdict = "literal"
    elif flags:
        verdict = "protected discrepancy"
    elif conflicts:
        verdict = "conflicting evidence"
    elif (
        isolated or decision == "uncertain" or "common projection collision" in reasons
    ):
        verdict = "unresolved"
    elif decision == "different":
        verdict = "possible lexical difference"
    elif agreement:
        verdict = "possible match"
    else:
        verdict = "unresolved"
    return dict(
        status=verdict,
        support=support,
        agreement=agreement if len(agreement) > 1 else [],
        conflicts=conflicts,
        unavailable=unavailable,
        projectionMatches=matches,
        reasons=reasons,
        reviewRequired=a != b or bool(conflicts or unavailable),
        automaticMatch=a == b,
    )


def evaluate(pair: RequestPair, stop=None):
    token = cancel_event.set(stop)
    try:
        return _evaluate(pair)
    finally:
        cancel_event.reset(token)


def _evaluate(pair):
    start = perf_counter()
    a, b, lang = pair.reference, pair.hypothesis, pair.language
    base = local(a, b, lang)
    local_ms = round((perf_counter() - start) * 1000, 2)
    cache = {}
    sides = (
        [sarvam_transliteration.convert(t, lang, cache) for t in (a, b)]
        if pair.sarvam
        else None
    )
    advice = groq_reviewer.review(a, b, lang) if pair.groq else None
    assisted = combine(base, sides, advice)
    return dict(
        **base,
        localReview=review_risks(base["v9"], base["protected"]),
        profile="hybrid-review-2",
        sarvam=sides,
        groq=advice,
        assisted=assisted,
        localMs=local_ms,
        totalMs=round((perf_counter() - start) * 1000, 2),
    )
