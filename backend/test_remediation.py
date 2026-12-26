"""Regression tests for local review, retained history and provider accounting."""

import json

import httpx
import pytest
from fastapi.testclient import TestClient

from . import hybrid_evaluator as he
from . import hybrid_fields, main, metrics, multilingual
from .test_contract import post, wait


@pytest.mark.parametrize(
    "a,b",
    [
        ("one hundred and five", "105"),
        ("twenty-five rupees", "25 rupees"),
        ("1.5 lakh", "150000"),
        ("2.75 crore", "27500000"),
        ("five hundred point five zero rupees", "₹500.50"),
        ("five hundred point zero five rupees", "₹500.05"),
        ("पच्चीस रुपये", "25 रुपये"),
        ("पंचवीस रुपये", "25 रुपये"),
        ("tin laakh rupaye", "₹3,00,000"),
        ("५ किलो", "5 kg"),
        ("9 AM", "९ एएम"),
        ("23:05", "11:05 PM"),
        ("nakaa", "नका"),
        ("rahne do", "रहने दो"),
        ("kaal", "काळ"),
        ("nahee", "नहीं"),
        ("25 percent", "२५%"),
    ],
)
def test_single_review(a, b):
    r = {}
    main.enrich(r, a, b, "", "mr-IN")
    assert r["reviewVersion"] == "local-fields-3"
    assert not r["risks"]
    result = he.evaluate(he.RequestPair(reference=a, hypothesis=b, language="mr-IN"))
    assert result["localReview"]["risks"] == r["risks"]
    assert result["sarvam"] is result["groq"] is None
    assert result["strict"]["score"] == metrics.score(a, b)
    assert result["v9"] == multilingual.analyze(
        a, b, language="mr-IN", diagnostics=True
    )


@pytest.mark.parametrize(
    "a,b,kind",
    [
        ("5 mL", "5 ML", "quantity"),
        ("5 ML", "5 mL", "quantity"),
        ("5 mg", "50 mg", "number"),
        ("10:30:05", "10:30:06", "time"),
        ("9 AM", "९ पीएम", "time"),
        ("Monday", "संडे", "temporal"),
        ("cancel mat karna", "cancel karna", "negation"),
        ("OTP AB012", "OTP Ab012", "identifier"),
        ("1.5 lakh", "15000", "number"),
        ("₹500.50", "₹500.05", "number"),
        ("twenty-five dollars", "25 rupees", "currency"),
        ("5 ng", "5 ug", "quantity"),
    ],
)
def test_local_conflict(a, b, kind):
    r = {}
    main.enrich(r, a, b, "", "hi-IN")
    assert kind in {f["kind"] for f in r["risks"]}
    assert kind in hybrid_fields.compare(a, b, "hi-IN")["flags"]


def test_ambiguity_and_original_evidence():
    assert hybrid_fields.extract("kaal", "mr-IN")["uncertain"]
    assert hybrid_fields.extract("09:56:78", "hi-IN")["uncertain"]
    assert hybrid_fields.extract("five - three", "hi-IN")["amounts"][1]["value"] == "-3"
    for term in ["insulin", "Ravi"]:
        r = {}
        main.enrich(r, term, "other", term, "hi-IN")
        assert any(x["kind"] == "marked phrase or unit" for x in r["risks"])
    assert multilingual.analyze("five hundred point five zero rupees", "₹500.50")[
        "risks"
    ]


@pytest.fixture
def owner(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "db", str(tmp_path / "runs.db"))
    monkeypatch.setattr(main, "jobs", {})
    monkeypatch.setattr(main, "key", lambda: "offline")
    monkeypatch.setenv("VOICE_DEPLOYMENT", "auto")
    with TestClient(
        main.app, base_url="http://127.0.0.1:8765", client=("127.0.0.1", 4567)
    ) as c:
        yield c


def test_history_recovery_and_restart(owner):
    j = wait(owner, post(owner, reference="secret phrase"))
    main.jobs.clear()
    good = owner.get("/api/runs/" + j["id"]).json()
    assert "secret phrase" not in str(good)
    for i, data in enumerate(
        [None, "{", "[]", "{}", json.dumps(dict(good, id="other"))]
    ):
        main.query("INSERT INTO runs VALUES(?,?)", (str(i), data))
        assert owner.get("/api/runs/" + str(i)).status_code == 422
    res = owner.get("/api/runs")
    assert res.headers["X-History-Skipped"] == "5"
    assert res.json() == [good]
    assert len(main.query("SELECT id FROM runs")) == 6
    assert owner.delete("/api/runs/1").status_code == 200


def test_history_private(owner, monkeypatch):
    j = wait(owner, post(owner, reference="secret phrase", retain=True))
    url = "/api/runs/" + j["id"]
    for hdr in ("Forwarded", "X-Real-IP", "X-Forwarded-For", "X-Forwarded-Host"):
        for method, path in [
            ("GET", "/api/runs"),
            ("GET", url),
            ("POST", url + "/cancel"),
            ("DELETE", url),
        ]:
            assert (
                owner.request(method, path, headers={hdr: "localhost"}).status_code
                == 403
            )
    assert owner.get(url).status_code == 200
    monkeypatch.setenv("VOICE_DEPLOYMENT", "protected")
    assert owner.get(url).status_code == 403
    assert post(owner).status_code == 403


def test_empty_stt(owner, monkeypatch):
    monkeypatch.setattr(
        httpx, "post", lambda *a, **kw: httpx.Response(200, json={"transcript": ""})
    )
    j = wait(owner, post(owner, source="Live", approve=True, reference="ab cd"))
    r = j["rows"][0]
    assert r["emptyTranscript"] and any("Empty transcript" in x for x in r["warnings"])
    assert r["strict"]["delete"] == 2 and r["strict"]["wer"] == r["strict"]["cer"] == 1


def test_confirmed_amount_requires_correlated_extractions():
    row = {}
    main.enrich(row, "two thousand rupees", "fifteen hundred rupees", "", "hi-IN")
    (risk,) = row["risks"]
    assert (risk["kind"], risk["status"], risk["label"]) == (
        "number",
        "confirmed",
        "amount",
    )
    main.enrich(row, "two thousand rupees", "fifteen hundred dollars", "", "hi-IN")
    assert all(f["status"] == "review" for f in row["risks"])
