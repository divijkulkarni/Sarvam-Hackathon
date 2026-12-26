"""Bounded surface-span review. Independent of lexical scores and frozen V10."""

import unicodedata
from decimal import Decimal

import regex as re

from . import crossscript as cs
from . import hybrid_fields as hf
from . import xlit
from .routing import IDENTIFIER_MARKERS

VERSION = "surface-spans-2"
SUFFIX = {"la": "ला", "ला": "ला", "var": "वर", "वर": "वर", "madhe": "मध्ये", "मध्ये": "मध्ये"}
PROTECTED = (
    set(hf.NEG)
    | set(hf.NUM)
    | set(hf.DAYS)
    | set(hf.UNITS)
    | set(hf.COMMANDS)
    | set(IDENTIFIER_MARKERS)
)


def clean(s):
    return unicodedata.normalize("NFC", s).strip('.,!?।;:"“”()').casefold()


def parts(text, fields):
    """Consume only complete parsed amount spans. Keep source word offsets."""
    words = list(re.finditer(r"\S+", text))
    if len(words) > 120:
        return []
    pieces = []
    for m in words:
        # Preserve fractional prefixes such as .05 inside optional wrappers.
        s = (
            unicodedata.normalize("NFC", m[0])
            .lstrip(',!?।;:"“”()')
            .rstrip('.,!?।;:"“”()')
        )
        s = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in s)
        pieces.append(hf.TOKEN.findall(s))
    amounts = sorted(
        [(hf.TOKEN.findall(x["span"]), x) for x in fields["amounts"]],
        key=lambda pair: -len(pair[0]),
    )
    i = 0
    result = []
    while i < len(words):
        j = i + 1
        value = None
        for tokens, v in amounts:
            if not tokens or not pieces[i] or pieces[i][0] != tokens[0]:
                continue
            buf = []
            for end in range(i, min(i + 14, len(words))):
                buf.extend(pieces[end])
                if buf == tokens:
                    j = end + 1
                    value = (Decimal(v["value"]), v["unit"], v["sign"] == "-")
                    break
                if buf != tokens[: len(buf)]:
                    break
            if value is not None:
                amounts.remove((tokens, v))
                break
        start, stop = words[i].start(), words[j - 1].end()
        raw = text[start:stop]
        result.append(
            dict(
                start=start,
                end=stop,
                original=raw,
                words=j - i,
                key=clean(raw),
                amount=value,
                identifier=i > 0 and clean(words[i - 1][0]) in IDENTIFIER_MARKERS,
            )
        )
        i = j
    return result


def suffix(w):
    # Bounded Marathi dative and locative endings. No arbitrary joins, identifier or sign stripping.
    if w["amount"] or w["identifier"]:
        return None
    m = re.fullmatch(
        r"([\p{Latin}]{3,}|[\p{Devanagari}]{3,})(?:-?)(ला|la|वर|var|मध्ये|madhe)",
        w["key"],
    )
    if m and m[1] not in PROTECTED and re.fullmatch(r"[\p{L}\p{M}]+", m[1]):
        return m[1], SUFFIX[m[2]]
    return None


def group(text, items, other, stem_match):
    targets = [s for t in other if (s := suffix(t))]
    if not targets:
        return items
    result = []
    for t in items:
        if result and t["key"] in SUFFIX:
            prior = result[-1]
            stem = prior["key"]
            if (
                not prior["identifier"]
                and not prior["amount"]
                and prior["words"] == 1
                and re.fullmatch(r"[\p{L}\p{M}]{3,}", stem)
                and stem not in PROTECTED
                and prior["original"].casefold() == stem
                and any(
                    ending == SUFFIX[t["key"]] and stem_match(stem, s)
                    for s, ending in targets
                )
            ):
                raw = text[prior["start"] : t["end"]]
                result[-1] = dict(
                    prior, original=raw, end=t["end"], key=stem + t["key"], words=2
                )
                continue
        result.append(t)
    return result


def vowel_length(x, y):
    """A possible length contrast is uncertainty, irrespective of word length."""
    a, b = sorted((x, y), key=len)
    return len(b) == len(a) + 1 and any(
        b == a[:i] + "a" + a[i:]
        for i in range(1, len(a))
        if a[i - 1] == "a" and a[i] not in "aeiou"
    )


def variant(x, y, lang):
    """Only Marathi onset and schwa candidates. A shared prediction alone is unsafe."""
    a, b = sorted((x, y), key=len)
    return (
        lang == "mr"
        and len(a) >= 4
        and (
            (a.startswith("z") and b == "zh" + a[1:])
            or ("yl" in a and b == a.replace("yl", "yal", 1))
        )
    )


def review(a, b, language, fields, diagnostic, risks):
    if language not in {"mr-IN", "hi-IN"} or not a.strip():
        return None
    lang = language[:2]
    left, right = parts(a, fields["reference"]), parts(b, fields["hypothesis"])
    if not left or (b.strip() and not right):
        return None
    cache = {}

    def predict(s, reverse=False, beam=False):
        key = s, reverse, beam
        if key not in cache:
            if len(cache) >= 48 or not xlit.ready() or len(s) > 32:
                return [] if beam else None
            try:
                cache[key] = (
                    xlit.alternatives(s, lang, reverse)[:8]
                    if beam
                    else xlit.propose(s, lang, reverse)
                )
            except Exception:
                cache[key] = [] if beam else None
        return cache[key]

    def stem_match(x, y):
        if x == y:
            return True
        if x.isascii() == y.isascii():
            return False
        roman, native = (x, y) if x.isascii() else (y, x)
        return predict(roman) == native and roman in predict(native, True, True)

    original = (left, right)
    if lang == "mr":
        left, right = (
            group(a, left, right, stem_match),
            group(b, right, left, stem_match),
        )
    existing = {}
    for col in (diagnostic or {}).get("columns") or []:
        r, h = col["reference"], col["hypothesis"]
        if r and h and col["match"] in cs.SUPPORTED[1:]:
            existing[
                r["start"], clean(r["original"]), h["start"], clean(h["original"])
            ] = col["match"]
    # Legacy V10 may withhold the whole diagnostic for a spoken decimal.
    # Reuse only independent side predictions on non-numeric single tokens.
    fallback = None
    if (
        diagnostic
        and not diagnostic.get("columns")
        and any(t["amount"] for t in left + right)
    ):
        fallback = [cs.predictions(side) for side in diagnostic["spans"]]

    def initial(r, h):
        x, y = r["key"], h["key"]
        if r["original"] == h["original"] and r["words"] == h["words"]:
            return "literal"
        if r["identifier"] or h["identifier"]:
            return "different"
        if r["amount"] or h["amount"]:
            return "quantity" if r["amount"] == h["amount"] else "different"
        if r["words"] == h["words"] and x == y and x and not re.search(r"[\d+-]", x):
            return "normalized"
        if lang == "mr" and (r["words"] != h["words"] or "-" in x + y):
            p, q = suffix(r), suffix(h)
            if p and q and p[1] == q[1] and stem_match(p[0], q[0]):
                return "suffix"
        if re.search(r"[\d+-]", x + y):
            return "different"
        if fallback and x.isascii() != y.isascii() and x and y:
            evidence = cs.kind(x, y, fallback)
            if evidence in cs.SUPPORTED[1:]:
                return evidence
        return existing.get((r["start"], x, h["start"], y), "pending")

    table = [[initial(r, h) for h in right] for r in left]
    anchors = {"literal", "normalized", "quantity", "suffix", *cs.SUPPORTED[1:]}
    _, path = cs.align(left, right, table, anchors)
    # An attached form elsewhere in a sentence must not license a deletion.
    if any(
        k != "suffix" and any(t and t["words"] > 1 and not t["amount"] for t in (r, h))
        for r, h, k in path
    ):
        left, right = original
        table = [[initial(r, h) for h in right] for r in left]
        _, path = cs.align(left, right, table, anchors)
    blocked = bool(fields["flags"] or risks)

    def classify(x, y):
        if (
            blocked
            or x in PROTECTED
            or y in PROTECTED
            or not all(re.fullmatch(r"[\p{L}\p{M}]+", w) for w in (x, y))
        ):
            return None
        if lang == "mr":
            for form, colloquial in ((x, y), (y, x)):
                if colloquial.endswith("यचं"):
                    formal = colloquial[:-1] + "े"
                    if form == formal or (
                        form.isascii()
                        and predict(form) == formal
                        and form in predict(formal, True, True)
                    ):
                        return "register"
        if x.isascii() and y.isascii() and variant(x, y, lang):
            a1, b1 = predict(x), predict(y)
            if a1 and a1 == b1:
                reverse = predict(a1, True, True)
                if any(z in reverse for z in (x, y)) and (
                    not x.startswith("z") and not y.startswith("z") or "झ" in a1
                ):
                    return "shared_native"
        if lang == "mr" and x.isascii() and y.isascii() and vowel_length(x, y):
            short, long = sorted((x, y), key=len)
            if short.startswith("a") and long == "a" + short:
                common = predict(long)
                # Only an isolated initial vowel contrast, with no other beam readings.
                if (
                    common
                    and common.startswith("आ")
                    and predict(long, False, True) == [common]
                    and set(predict(short, False, True)) == {common, "अ" + common[1:]}
                    and predict(common, True) == long
                ):
                    return "initial_length"
        if x.isascii() == y.isascii():
            return None
        roman, native = (x, y) if x.isascii() else (y, x)
        if len(roman) < 4:
            return None
        f = predict(roman)
        back = predict(native, True)
        if not f or not back:
            return None
        # For Marathi -yl-, require independent schwa and reverse evidence
        # before proposing a length-ambiguous reading across scripts.
        reading = cs.sound(native).lower()
        if (
            lang == "mr"
            and f == native
            and "yl" in roman
            and vowel_length(roman, reading)
        ):
            expanded = roman.replace("yl", "yal", 1)
            if predict(expanded) == native and {roman, expanded} <= set(
                predict(native, True, True)
            ):
                return "reading_variant"
        if f == native and variant(roman, reading, lang):
            if roman in predict(native, True, True) or cs.sound(
                native
            ).lower() in predict(native, True, True):
                return "reading_variant"
        if (
            lang == "mr"
            and f == native
            and native.startswith("झ")
            and roman.startswith("z")
            and roman in predict(native, True, True)
        ):
            return "marathi_onset"
        if back == roman and f != native and native in predict(roman, False, True):
            if (
                re.sub("[इई]", "इ", native) == re.sub("[इई]", "इ", f)
                or native.replace("ै", "े") == f
            ):
                return "vowel_variant"
        if (
            lang == "mr"
            and native in predict(roman, False, True)
            and cs.indic_loan_key(native) in cs.english_loan_forms(roman)
        ):
            if back.rstrip(back[-1]) + back[-1] == cs.indic_loan_key(
                native
            ) and back.endswith(back[-1] * 2):
                return "loan_candidate"
        return None

    counts = dict(
        literal=0, deterministic=0, proposed=0, unresolved=0, different=0, deleted=0
    )
    columns = []
    inserted = 0

    def public(t):
        return {k: t[k] for k in ("start", "end", "original", "words")} if t else None

    for i, (r, h, k) in enumerate(path):
        if k == "inserted":
            inserted += h["words"]
            label = k
        elif k in ("literal", "deleted", "different"):
            label = k
        elif k in ("normalized", "quantity"):
            label = "deterministic"
        elif k in anchors:
            label = "proposed"
        else:
            nearby = any(z in anchors for _, _, z in path[max(0, i - 2) : i + 3])
            reason = classify(r["key"], h["key"]) if nearby else None
            if reason == "register":
                # Restrict to the Marathi infinitive + present copula construction.
                if (
                    i + 1 == len(path)
                    or path[i + 1][2] not in anchors
                    or not all(
                        t and (t["key"] == "आहे" or predict(t["key"]) == "आहे")
                        for t in path[i + 1][:2]
                    )
                ):
                    reason = None
            if reason:
                k = reason
                label = "proposed"
            elif (
                r["key"].isascii() != h["key"].isascii()
                or vowel_length(r["key"], h["key"])
                or variant(r["key"], h["key"], lang)
            ):
                label = "unresolved"
            else:
                label = "different"
        if k == "pending":
            k = "insufficient evidence" if label == "unresolved" else "lexical change"
        if r:
            counts[label] += r["words"]
        columns.append(
            dict(reference=public(r), hypothesis=public(h), status=label, evidence=k)
        )
    errors = sum(
        c["status"] in ("unresolved", "different", "deleted", "inserted")
        for c in columns
    )
    uncertain = any(s["uncertain"] for s in (fields["reference"], fields["hypothesis"]))
    return dict(
        method=VERSION,
        referenceWords=sum(counts.values()),
        counts=counts,
        insertions=inserted,
        columns=columns,
        units=len(left),
        errors=errors,
        wer=None if blocked or uncertain else errors / len(left),
        protectedConflict=blocked,
        ambiguous=uncertain,
        precisionChanged=bool(fields.get("precisionChanged")),
    )
