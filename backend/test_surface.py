import pytest

from . import hybrid_fields as hf
from . import main, metrics, surface, xlit


def check(a, b, lang="mr-IN"):
    d = surface.review(a, b, lang, hf.compare(a, b, lang), None, [])
    assert d["referenceWords"] == sum(d["counts"].values()) == len(a.split())
    for col in d["columns"]:
        for key, s in (("reference", a), ("hypothesis", b)):
            t = col[key]
            if t:
                assert s[t["start"] : t["end"]] == t["original"]
    return d


@pytest.mark.parametrize(
    "a,b",
    [
        ("five hundred point five zero", "500.50"),
        ("five hundred point zero five", "500.05"),
        ("five hundred point five zero rupees", "₹500.50"),
        ("1.5 lakh", "150000"),
        ("पाँच रुपये", "₹5"),
        ("नऊ", "9"),
        ("500 rupees 50 paise", "₹500.50"),
        ("०.०५", "0.05"),
    ],
)
def test_values(a, b):
    for x, y in ((a, b), (b, a)):
        d = check(x, y)
        assert (
            d["counts"]["deterministic"] == len(x.split())
            and d["units"] == 1
            and d["wer"] == 0
        )


@pytest.mark.parametrize(
    "a,b",
    [
        ("500.50", "500.05"),
        ("5 mg", "50 mg"),
        ("5 mL", "5 ML"),
        ("-5", "5"),
        ("monday", "friday"),
        ("7 am", "7 pm"),
        ("do not send", "send"),
        ("cancel", "confirm"),
        ("id AB-7", "id AB7"),
        ("12/04/2026", "13/04/2026"),
        ("आज नाही", "आज"),
        ("send 1", "send 2"),
    ],
)
def test_change(a, b):
    d = check(a, b)
    assert d["errors"] and not d["counts"]["proposed"]
    if hf.compare(a, b, "mr-IN")["flags"]:
        assert d["wer"] is None


@pytest.mark.parametrize(
    "a,b",
    [
        ("office la", "officela"),
        ("pune la", "punela"),
        ("घरावर", "घरा वर"),
        ("table var", "tablevar"),
        ("bank madhe", "bankmadhe"),
        ("office-ला", "officela"),
    ],
)
def test_bounds(a, b):
    for x, y in ((a, b), (b, a)):
        d = check(x, y)
        assert d["counts"]["proposed"] == len(x.split()) and d["units"] == 1


@pytest.mark.parametrize(
    "a,b",
    [
        ("ab cd", "abcd"),
        ("office la", "officevar"),
        ("id office la", "id officela"),
        ("reverse", "rivers"),
        ("din", "deen"),
        ("kam", "kaam"),
        ("जायचे होते", "जायचं होते"),
        ("जायचे", "जायचं"),
    ],
)
def test_abstain(a, b):
    d = check(a, b)
    assert not d["counts"]["proposed"] and d["errors"]


def test_register():
    assert check("घरी यायचे आहे", "घरी यायचं आहे")["counts"]["proposed"] == 1


def test_unavailable(monkeypatch):
    monkeypatch.setattr(xlit, "ready", lambda: False)
    assert check("aaj email", "aaj ईमेल", "hi-IN")["counts"]["unresolved"] == 1
    assert surface.review("a", "a", "en-IN", {}, None, []) is None
    assert (
        surface.review("", "a", "hi-IN", hf.compare("", "a", "hi-IN"), None, []) is None
    )
    assert check("a b", "")["counts"]["deleted"] == 2
    assert check("a", "a b c")["insertions"] == 2


def test_rates():
    a, b = "कि", "कि x y"
    score = metrics.score(a, b)
    m = metrics.matches(a, b, score)
    assert score["wer"] == 2 and m["insertions"] == 2
    assert m["wordRate"] == m["characterRate"] == 1 and m["matchedCharacters"] == 2
    assert metrics.matches("", b, None) is None
    assert metrics.matches(a, "", metrics.score(a, ""))["characterRate"] == 0
    assert (
        metrics.matches("a b", "a c", metrics.score("a b", "a c"))["characterRate"]
        == 2 / 3
    )


@pytest.mark.skipif(not xlit.ready(), reason="optional IndicXlit")
@pytest.mark.parametrize(
    "a,b,lang",
    [
        ("jayla", "jayala", "mr"),
        ("zala", "zhala", "mr"),
        ("zali", "zhali", "mr"),
        ("aahe", "ahe", "mr"),
        ("office la", "ऑफिसला", "mr"),
        ("office-ला", "ऑफिसला", "mr"),
        ("jayche", "जायचं", "mr"),
        ("email", "ईमेल", "hi"),
        ("message", "मैसेज", "hi"),
        ("mujhe", "मुझे", "hi"),
        ("Pune", "पुणे", "hi"),
    ],
)
def test_evidence(a, b, lang):
    r = {}
    end = " आहे" if lang == "mr" else " है"
    main.enrich(r, a + end, b + end, "", lang + "-IN", None)
    assert r["contextReview"]["counts"]["proposed"] == len(a.split())


@pytest.mark.skipif(not xlit.ready(), reason="optional IndicXlit")
@pytest.mark.parametrize(
    "a,b",
    [
        ("kala", "kaala"),
        ("tala", "taala"),
        ("mara", "maara"),
        ("pala", "paala"),
        ("mala", "maala"),
        ("dana", "daana"),
        ("sara", "saara"),
        ("jana", "jaana"),
    ],
)
def test_short_hindi_vowel_length_abstains(a, b):
    r = {}
    main.enrich(r, a + " hai", b + " hai", "", "hi-IN", None)
    cr = r["contextReview"]
    assert cr["counts"]["proposed"] == 0 and cr["errors"] >= 1


def test_punctuation_wrapped_amount_and_precision_flag():
    for raw in ("(₹500)", '"₹500"'):
        d = check(raw, "₹500", "hi-IN")
        assert d["counts"]["deterministic"] == 1 and d["wer"] == 0
        assert d["columns"][0]["reference"]["original"] == raw
    p = check("₹500.50", "₹500.5", "hi-IN")
    assert p["precisionChanged"] is True


@pytest.mark.parametrize(
    "a,b", [(".5", "0.5"), ("(.05)", "0.05"), ("“₹500.50”", "₹500.5")]
)
def test_wrapped_decimal_value(a, b):
    for x, y in ((a, b), (b, a)):
        d = check(x, y, "hi-IN")
        assert d["wer"] == 0 and d["counts"]["deterministic"] == 1
    assert check("(.5)", "5", "hi-IN")["protectedConflict"]


@pytest.mark.parametrize(
    "a,b,lang",
    [
        ("palna", "paalna", "hi"),
        ("palne", "paalne", "hi"),
        ("palna", "पालना", "hi"),
        ("ajar", "aajar", "mr"),
        ("asha", "aasha", "mr"),
    ],
)
def test_length_alone_never_licenses_proposal(a, b, lang):
    for x, y in ((a, b), (b, a)):
        r = {}
        main.enrich(r, x + " hai", y + " hai", "", lang + "-IN", None)
        cr = r["contextReview"]
        assert (
            cr["counts"]["unresolved"] == 1 and cr["errors"] == 1 and cr["wer"] == 0.5
        )


@pytest.mark.skipif(not xlit.ready(), reason="optional IndicXlit")
def test_marathi_schwa_reading():
    d = check("jayla आहे", "जायला आहे")
    assert d["columns"][0]["evidence"] == "reading_variant"
