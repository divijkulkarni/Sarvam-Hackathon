from concurrent.futures import ThreadPoolExecutor

import pytest

from . import xlit
from .metrics import score
from .multilingual import PROTECTED, analyze
from .provider import LANG
from .routing import CAPABILITIES, TESTED, process, script


@pytest.mark.parametrize("word", "আজ આજે இன்று ఈరోజు ಇಂದು ഇന്ന് ਅੱਜ اليوم ଆଜି 東京".split())
def test_unicode_identity(word):
    d = analyze(word, word)
    assert d["available"]
    assert score(d["enhancedRef"], d["enhancedText"])["ger"] == 0
    assert d["semanticCoverage"] == "unsupported"


def test_unknown_local():
    d = analyze("kal ghar 42", "कल घर 42")
    assert not d["available"]
    assert d["enhancedRef"] == "kal ghar 42"
    diag = d["diagnostic"]
    assert diag["literal"] == 1 and diag["proposed"] == 2
    assert diag["comparable"] == 3 and diag["unresolved"] == 0
    assert diag["score"]["evidence"]["reading"] == 2


@pytest.mark.parametrize(
    "a,b",
    [
        ("kam", "kaam"),
        ("कम", "काम"),
        ("कला", "काला"),
        ("दिन", "दीन"),
        ("है", "हैं"),
        ("कल", "काल"),
    ],
)
def test_distinct(a, b):
    d = analyze(a, b)
    assert d["available"] and score(d["enhancedRef"], d["enhancedText"])["replace"] == 1


@pytest.mark.parametrize("word", "আজ આજે இன்று ఈరోజు ಇಂದು ഇന്ന് ਅੱਜ اليوم ଆଜି 東京".split())
def test_edits(word):
    for a, b, kind in [
        (word, word + " " + word, "insert"),
        (word + " " + word, word, "delete"),
        (word, word + word, "replace"),
    ]:
        d = analyze(a, b)
        assert d["available"]
        assert score(d["enhancedRef"], d["enhancedText"])[kind] == 1


def test_grapheme_and_scripts():
    assert script("क्‍ष")["counts"] == {"Devanagari": 2}
    assert script("aবাংলা १२३")["counts"].keys() == {"Latin", "Bengali"}
    assert analyze("café", "cafe\u0301")["enhancedText"] == "café"
    assert analyze("hello আজ", "hello আজ")["available"]
    assert not analyze("hello আজ", "hello આજે")["available"]
    assert not analyze("", "text")["available"]
    assert set(CAPABILITIES) == set(LANG) - {"unknown"}
    assert len(TESTED) == 9


@pytest.mark.parametrize(
    "value",
    [
        "-₹2,750.50",
        "₹१,५०,०००",
        "fifteen hundred rupees",
        "1500 रुपीस",
        "12%",
        "2026-11-24",
        "09:42",
        "9876543210",
        "account 000345",
        "AB-123",
        "20 kg",
        "मत",
        "not",
        "नहीं",
        "नको",
    ],
)
def test_guard(value):
    def never(*args):
        raise AssertionError

    spans = process(value, "hi-IN", PROTECTED, never)
    assert spans and all(
        t["method"] == "protected" and t["proposal"] is None for t in spans
    )
    assert all(value[t["start"] : t["end"]] == t["original"] for t in spans)


def test_no_reference_leakage(monkeypatch):
    monkeypatch.setattr(xlit, "ready", lambda: True)
    monkeypatch.setattr(
        xlit, "propose", lambda word, lang, reverse: "suggestion" if reverse else "सुझाव"
    )

    def pair(a, b):
        return analyze(a, b, language="hi-IN", diagnostics=True)["diagnostic"]["spans"]

    first = pair("quasar software", "पहाड़")
    assert first[1] == pair("unfamiliar", "पहाड़")[1]
    assert first[0] == pair("quasar software", "दूसरा")[0]
    assert first[0][1]["original"] == "software" and first[0][1]["ambiguous"]
    assert process("software", "en-IN", PROTECTED, xlit.propose)[0]["proposal"] is None
    assert (
        process("novel", "unknown", PROTECTED, xlit.propose)[0]["reason"]
        == "ambiguous language"
    )
    assert process("novel", "as-IN", PROTECTED, xlit.propose)[0]["reason"].startswith(
        "unsupported"
    )


def test_failure_and_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("VOICE_XLIT_DIR", str(tmp_path))
    assert not xlit.ready()
    d = analyze("Wellington", "वेलिंग्टन", language="hi-IN", diagnostics=True)
    assert not d["available"] and "model unavailable" in d["diagnostic"]["reasons"]
    with pytest.raises(ValueError, match="checksum"):
        xlit.verify("indicxlit-vocab.txt", b"wrong")

    def broken(*args):
        raise RuntimeError("sensitive message")

    monkeypatch.setattr(xlit, "ready", lambda: True)
    monkeypatch.setattr(xlit, "propose", broken)
    d = analyze("Wellington", "वेलिंग्टन", language="hi-IN", diagnostics=True)
    assert "processing failure" in d["diagnostic"][
        "reasons"
    ] and "sensitive" not in str(d)
    assert analyze("hello", "hello")["available"]


def test_cache_lifetime():
    calls = []

    def model(w, *args):
        calls.append(w)
        return None

    with ThreadPoolExecutor(2) as workers:
        results = list(
            workers.map(
                lambda _: process("unknown " * 400, "hi-IN", PROTECTED, model), range(2)
            )
        )
    assert results[0] == results[1] and len(results[0]) == 400 and len(calls) == 2
    assert all(t["reason"] == "unsupported input" for t in results[0])


@pytest.mark.parametrize(
    "a,b",
    [
        ("12%", "12"),
        ("₹1500", "₹15000"),
        ("कम", "काम"),
        ("AB-742", "AB-724"),
        ("09:02", "09:20"),
        ("2025-12-23", "2026-12-23"),
        ("नहीं", "हाँ"),
        ("₹42", "$42"),
    ],
)
def test_protected_contrasts(a, b):
    d = analyze(a, b)
    assert d["enhancedRef"] != d["enhancedText"]


def test_generated_unit_codes_are_script_neutral():
    d = analyze("मूल्य ₹500", "मूल्य 500")
    assert d["available"] and d["risks"][0]["kind"] == "currency"
