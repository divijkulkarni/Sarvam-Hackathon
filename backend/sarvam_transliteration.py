"""One input at a time. No target-conditioned decoding or persistence."""

import unicodedata

import regex as re

from .hybrid_cloud import post


def convert(text, language, cache=None):
    if language not in ("hi-IN", "mr-IN") or not text.strip() or len(text) > 1000:
        raise ValueError("Invalid transliteration input")
    native = bool(re.search(r"\p{Devanagari}", text))
    latin = bool(re.search(r"\p{Latin}", text))
    if not native and not latin:
        return dict(status="no_letters", attempts=0)
    source, target = (language, "en-IN") if native else ("en-IN", language)
    key = (text, source, target)
    if cache is not None and key in cache:
        return dict(
            cache[key],
            cached=True,
            attempts=0,
            characters=0,
            estimatedINR=0,
            latencyMs=0,
        )

    def validate(body):
        result = body["transliterated_text"]
        if (
            not isinstance(result, str)
            or not result.strip()
            or len(result) > 5000
            or body["source_language_code"] != source
        ):
            raise ValueError

        def digits(t):
            return re.findall(
                r"\d+(?:[.,:/-]\d+)*",
                "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in t),
            )

        def punct(t):
            return re.findall(r"[\p{P}\p{Sc}+-]", t)

        def terms(t):
            return re.findall(r"[A-Za-z]+", t)

        return dict(
            text=result,
            digitChanges=digits(text) != digits(result),
            punctuationChanges=punct(text) != punct(result),
            latinTermsChanged=[x for x in terms(text) if x not in terms(result)],
            possibleNamesChanged=[
                x for x in terms(text) if x.istitle() and x not in terms(result)
            ],
        )

    res = post(
        "sarvam",
        dict(
            input=text,
            source_language_code=source,
            target_language_code=target,
            numerals_format="international",
            spoken_form=False,
        ),
        validate,
    )
    res.update(source=source, target=target, mixed=native and latin)
    if cache is not None and res["status"] == "ok" and len(cache) < 128:
        cache[key] = res
    return res
