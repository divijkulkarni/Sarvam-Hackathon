import pytest

from . import main
from .context import review_fields
from .multilingual import analyze
from .validation import Case, evaluate, summary


@pytest.mark.parametrize(
    "lang,a,b",
    [
        ("hi-IN", "nahin", "नहीं"),
        ("hi-IN", "nahi", "नही"),
        ("mr-IN", "naka", "नका"),
        ("mr-IN", "nako", "नको"),
        ("mr-IN", "nahi", "नाही"),
    ],
)
def test_negatives(lang, a, b):
    d = analyze(a, b, language=lang)
    assert not d["available"]
    assert (
        d["diagnostic"]["score"]["wer"] == d["diagnostic"]["score"]["projectedCer"] == 0
    )
    assert d["diagnostic"]["columns"][0]["match"] == "polarity"


@pytest.mark.parametrize(
    "a,b",
    [
        ("nahi", "मत"),
        ("nahi bhejo", "भेजो"),
        ("nahi", "नाही"),
        ("nahi 27800", "नहीं 28700"),
        ("nahi ₹250", "नहीं $250"),
        ("nahi ID ABC", "नहीं ID ABD"),
    ],
)
def test_negative_controls(a, b):
    assert analyze(a, b, language="hi-IN")["diagnostic"]["score"]["errors"] > 0


@pytest.mark.parametrize(
    "a,b,k",
    [
        ("10:15", "10:16", "time"),
        ("13/11/2025", "13/11/2026", "date"),
        ("AB-254", "AB-245", "identifier"),
        ("4 mg", "4 kg", "quantity"),
        ("9999999999", "9999999998", "phone"),
    ],
)
def test_fields(a, b, k):
    assert k in review_fields(a, b)
    assert not review_fields(a, a)


def test_review():
    assert "potential semantic change" in [
        f["kind"] for f in analyze("ultrasound", "echocardiogram")["risks"]
    ]


def test_failure(monkeypatch):
    def broken(*args, **kwargs):
        raise ValueError()

    monkeypatch.setattr(main, "analyze", broken)
    r = {"text": "saved"}
    main.enrich(r, "a", "b", "")
    assert r["text"] == "saved" and not r["available"]


def test_runner():
    c = Case(
        id="demo",
        language="en-IN",
        reference="four red bikes",
        hypothesis="four bikes",
        category="delete",
        relationship="different",
        expectedErrors=1,
        source="synthetic",
        validation="draft",
        partition="development",
    )
    row = evaluate(c)
    assert row["deletions"] == 1 and summary([row])["negativeRejection"]["value"] == 1
    assert "bikes" not in str(row)


@pytest.fixture
def speech(monkeypatch):
    from pathlib import Path

    from . import synthetic as s

    for k, v in dict(
        key=lambda: "mock", CAP=None, BUDGET=None, LIMITS_VALID=True
    ).items():
        monkeypatch.setattr(s.provider, k, v)
    c = s.Fixtures.model_validate_json(
        (Path(__file__).parents[1] / "docs/v8-smoke.json").read_bytes()
    ).cases[0]
    return s, c


def test_budget_cancel(speech, monkeypatch):
    s, c = speech
    calls = []
    monkeypatch.setattr(s.httpx, "post", lambda *args, **kwargs: calls.append(1))
    assert s.Run(0.001).one(c)["error"] == "Run limit"
    run = s.Run()
    run.cancel.set()
    assert run.one(c)["error"] == "Cancelled" and calls == []


def test_rate(speech, monkeypatch):
    s, c = speech
    monkeypatch.setattr(
        s.httpx,
        "post",
        lambda *args, **kwargs: s.httpx.Response(429, headers={"Retry-After": "90"}),
    )
    run = s.Run(retries=2)
    assert "Rate limited" in run.one(c)["error"] and len(run.events) == 1


def test_resume(speech, tmp_path, monkeypatch):
    s, c = speech
    buf = s.io.BytesIO()
    with s.wave.open(buf, "wb") as f:
        f.setparams((1, 2, 16000, 0, "NONE", ""))
        f.writeframes(bytes(32000))
    responses = iter(
        [
            {"audios": [s.base64.b64encode(buf.getvalue()).decode()]},
            {"transcript": c.reference},
        ]
    )
    monkeypatch.setattr(
        s.httpx,
        "post",
        lambda *args, **kwargs: s.httpx.Response(200, json=next(responses)),
    )
    run = s.Run(cache=tmp_path)
    assert run.one(c)["evaluation"]["wer"] == 0 and len(run.events) == 2
    replay = s.Run(cache=tmp_path)
    result = replay.report([replay.one(c)])
    assert (
        result["requests"] == 0
        and result["cacheHits"] == 2
        and c.reference not in str(result)
    )


def test_no_public_speech(speech, monkeypatch):
    from fastapi.testclient import TestClient

    s, c = speech
    monkeypatch.setattr(main, "personal", lambda req: False)
    with TestClient(main.app) as client:
        assert (
            client.post(
                "/api/validation/speech",
                json=c.model_dump(),
                headers={"x-confirm-synthetic": "paid"},
            ).status_code
            == 403
        )


@pytest.mark.parametrize(
    "a,b",
    [
        (".5 mg", "5 mg"),
        ("-.25 ml", "25 ml"),
        ("-.5", ".5"),
        ("dose.5", "dose 5"),
        ("₹.५०", "₹५०"),
        ("nahi .5 mg", "नहीं 5 mg"),
    ],
)
def test_shorthand_decimal_abstains(a, b):
    from .metrics import normalize

    d = analyze(a, b, language="hi-IN")
    assert normalize(a) != normalize(b)
    assert d["enhancedRef"] != d["enhancedText"]
    assert not d["available"] and not (d["diagnostic"] or {}).get("score")
    assert "numeric expression" in {f["kind"] for f in d["risks"]}


@pytest.mark.parametrize(
    "a,b", [("-5 mg", "5 mg"), ("-₹500", "₹500"), ("5%", "5"), ("5‰", "5%")]
)
def test_normalized_numeric_marks(a, b):
    from .metrics import normalize

    assert normalize(a) != normalize(b)
    assert normalize(normalize(a)) == normalize(a)


@pytest.mark.parametrize("a,b", [("nahi", "mat"), ("नहीं", "मत"), ("nahi", "मत")])
def test_changed_negative_class(a, b):
    d = analyze(a, b, detected="hi-IN")
    assert any(f["kind"] == "negation" and f["status"] == "review" for f in d["risks"])
    assert not analyze("nahin", "नहीं", language="hi-IN")["risks"]


def test_validation_optional_target_and_lexical_rates():
    case = Case(
        id="untargeted",
        language="en-IN",
        reference="A!",
        hypothesis="a",
        category="case",
        relationship="different",
        source="synthetic",
        validation="draft",
        partition="development",
    )
    row = evaluate(case)
    assert row["strictCer"] == row["strictWer"] == 1
    assert row["normalizedCer"] == row["normalizedWer"] == 0
    assert summary([row])["errorPreservation"] == {"n": 0, "d": 0, "value": None}


def test_case_sensitive_unit_abstention():
    d = analyze("5 mg", "5 Mg")
    assert not d["available"] and d["processingMode"] == "review"
    assert "quantity" in {f["kind"] for f in d["risks"]}
    assert analyze("Rs.500", "₹500")["enhancedRef"] == "inr 500"
