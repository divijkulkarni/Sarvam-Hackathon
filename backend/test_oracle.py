import itertools
import math

import pytest

from . import metrics as m


def oracle(a, b):
    d = list(range(len(b) + 1))
    for x in a:
        row = [d[0] + 1]
        for i, y in enumerate(b):
            row.append(min(row[-1] + 1, d[i + 1] + 1, d[i] + (x != y)))
        d = row
    return d[-1]


@pytest.mark.parametrize(
    "a,b,ops",
    [
        ("hello world", "hello world", "000"),
        ("hello world", "hello India", "100"),
        ("hello beautiful world", "hello world", "010"),
        ("hello world", "hello beautiful world", "001"),
        ("hello world", "", "020"),
        ("a", "a b c d", "003"),
        ("go go go", "go go", "010"),
        ("", "hello", None),
        ("", "", None),
        ("मेरा नाम दिविज है", "मेरा नाम राहुल है", "100"),
        ("माझे नाव दिविज आहे", "माझे नाव राहुल आहे", "100"),
        ("kal meri meeting hai", "kal meri booking hai", "100"),
        ("do not cancel my order", "do cancel my order", "010"),
    ],
)
def test_cases(a, b, ops):
    r = m.score(a, b)
    if not ops:
        assert r is None
        return
    assert [r[k] for k in ["replace", "delete", "insert"]] == list(map(int, ops))
    assert r["wer"] == oracle(a.split(), b.split()) / len(a.split())
    assert r["percent"] == pytest.approx(r["wer"] * 100)


def test_oracle():
    words = [
        " ".join(t)
        for n in range(1, 5)
        for t in itertools.product(["a", "क"], repeat=n)
    ]
    for a, b in itertools.product(words, words + [""]):
        r = m.score(a, b)
        assert r["errors"] == oracle(a.split(), b.split())
        assert r["cer"] == oracle(a, b) / len(a)
        for i, t in enumerate([a, b], 1):
            assert [p[i] for p in r["alignment"] if p[i]] == t.split()
    for a, b in [
        ("cat", "cut"),
        ("abc", "ab"),
        ("abc", "abcd"),
        ("abc", "xyz"),
        ("क़", "क़"),
        ("क्ष", "क"),
        ("a\u200b", "a"),
        ("कि", "क"),
    ]:
        assert m.score(a, b)["cer"] == oracle(a, b) / len(a)
    assert m.score("कि", "क")["ger"] == 1
    assert m.normalize("  É!  क़") == m.normalize("e\u0301 क़")
    assert m.normalize("Uh, HI! ५", fillers="uh") == "hi 5"
    assert m.normalize("५!", False, False) == "५!"


@pytest.mark.parametrize(
    "s",
    "Hello Pune|मुझे टिकट चाहिए।|मला पुण्याला जायचे आहे.|எனக்கு ஒரு டிக்கெட் வேண்டும்.|నాకు ఒక టికెట్ కావాలి.|আমার একটি টিকিট দরকার।|મારે એક ટિકિટ જોઈએ છે.|Kal morning meri meeting Pune mein hai.|आज माझी project presentation आहे.|मुझे ₹1500 का payment करना है.|ಕನ್ನಡ|മലയാളം|ਪੰਜਾਬੀ|ଓଡ଼ିଆ|اردو".split(
        "|"
    ),
)
def test_scripts(s):
    assert m.normalize(s) and m.score(s, s)["cer"] == 0
    assert m.normalize(m.normalize(s)) == m.normalize(s)


@pytest.mark.parametrize(
    "a,b,term",
    [
        ("₹1500", "₹15000", ""),
        ("do not cancel", "do cancel", ""),
        ("Pune", "Mumbai", "Pune"),
        ("15 January", "16 January", ""),
        ("7 PM", "7 AM", ""),
        ("Rahul", "Rohit", "Rahul"),
        ("three boxes", "thirty boxes", ""),
        ("कैंसिल मत करना", "कैंसिल करना", ""),
        ("10 kg", "10 g", ""),
        ("15 January", "15 February", ""),
        ("minus -5", "minus 5", ""),
    ],
)
def test_field(a, b, term):
    assert m.risks(a, b, term)
    assert not m.risks(a, a, term)
    assert not m.risks("१५००", "1500", "")


def test_rates():
    r = m.aggregate(
        [
            dict(latency=1, normalized=m.score(a, a + " x"))
            for a in ["one two", "1 2 3 4 5 6 7 8"]
        ]
        + [{"error": "fail"}, dict(latency=None, normalized=None)]
    )
    assert (r["micro"], r["macro"], r["failed"], r["unscored"]) == (0.2, 0.3125, 1, 1)
    assert m.regression(0.10, 0.15) == pytest.approx(5)
    assert m.relative(0.10, 0.15) == pytest.approx(0.5) and m.relative(0, 0.1) is None
    for seconds, expected in [(60, 0.49), (120, 0.98), (30, 0.245), (300, 2.45)]:
        assert m.cost(seconds, 0.49) == pytest.approx(expected)
    assert m.rtf(2, 10) == 0.2 and m.rtf(10, 5) == 2 and m.rtf(1, 1e-12) == 1e12
    for v in [0, -1, math.nan, math.inf, None]:
        assert m.rtf(1, v) is None


@pytest.mark.parametrize(
    "values,expected",
    [
        ([3, 5, 11, 18, 25, 40], ("15 dB", "10 dB")),
        ([0, 20], ("30 dB", None)),
        ([30], (None, "Clean")),
        ([5, 25, 15, 35], ("Clean", "30 dB")),
        ([0, None, 30], ("Clean", "20 dB")),
        ([None], (None, None)),
    ],
)
def test_boundary(values, expected):
    rows = [
        dict(label=k, normalized={"wer": v / 100} if v is not None else None)
        for v, k in zip(values, ["Clean", "30 dB", "20 dB", "15 dB", "10 dB", "5 dB"])
    ]
    b = m.boundary(rows, 0.2)
    assert (b["last"], b["first"]) == expected
    if None in values:
        assert b.get("missing")
    if values == [5, 25, 15, 35]:
        assert b.get("recovery")
