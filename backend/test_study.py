"""Synthetic cases and local contract tests. No human judgments."""

import json
import random

import pytest
from fastapi.testclient import TestClient

from . import main, study, xlit
from .metrics import normalize, score
from .multilingual import analyze


def manifest():
    return json.loads((study.DOCS / "v9-development.json").read_bytes())


def single(**kwargs):
    d = manifest()
    d["cases"] = [dict(d["cases"][0], **kwargs)]
    return d


@pytest.mark.parametrize(
    "change",
    [
        {"reference": "  "},
        {"annotation": "pending"},
        {"reference": "a" * 501},
        {"reference": "bad\ud800"},
        {"language": "zz"},
        {"partition": "independent"},
        {"reviewer": "authored-reviewer"},
        {"category": "\x00"},
        {"rights": "pending"},
        {"script": ""},
        {"codeSwitching": 1},
        {"expectedCritical": ["quantity", "quantity"]},
        {"mystery": 1},
        {"relationship": "equivalent"},
        {"provenance": "recording", "rights": "licensed"},
    ],
)
def test_invalid(change):
    with pytest.raises(ValueError):
        study.Study.model_validate(single(**change))


def test_identity_and_leakage():
    raw = manifest()
    a = study.Study.model_validate(raw)
    assert a == study.Study.model_validate_json(a.model_dump_json(by_alias=True))
    raw["cases"].reverse()
    assert a.digest() == study.Study.model_validate(raw).digest()
    raw["cases"][0]["notes"] = "changed"
    assert a.digest() != study.Study.model_validate(raw).digest()
    for update in (dict(id="other"), dict(reference="different")):
        d = single()
        d["cases"].append(dict(d["cases"][0], **update))
        with pytest.raises(ValueError):
            study.Study.model_validate(d)
    d = single(reference="Call the office before six")
    d["cases"].append(
        dict(
            d["cases"][0],
            id="ind",
            partition="independent",
            rights="licensed",
            provenance="external",
            annotation="pending",
            expectedCritical=None,
            relationship=None,
            reference="Call the office before six!",
            hypothesis="",
        )
    )
    for text in [
        "Call the office before six!",
        "Call the office before sixx",
        "NAHI",
        "Give 12 mg",
    ]:
        d["cases"][1]["reference"] = text
        with pytest.raises(ValueError):
            study.Study.model_validate(d)


def test_review_contract():
    # Artificial identities only exercise schema rules in memory.
    d = single(
        reference="different artificial test",
        partition="human-adjudicated",
        rights="licensed",
        provenance="external",
        annotation="adjudicated",
        reviewer="testA",
        adjudicator="testA",
        confidence="low",
    )
    with pytest.raises(ValueError):
        study.Study.model_validate(d)
    d["cases"][0]["adjudicator"] = "testB"
    study.Study.model_validate(d)


def test_quality_denominators():
    def row(r, d, expected=None, flags=()):
        return dict(relationship=r, decision=d, expectedCritical=expected, flags=flags)

    q = study.quality(
        [
            row("equivalent", "accept", [], ["quantity"]),
            row("equivalent", "reject"),
            row("equivalent", "abstain"),
            row("different", "accept"),
            row("different", "reject", ["quantity", "time"], ["quantity"]),
            row("different", "abstain"),
            row(None, "accept"),
            row("review", "reject"),
        ]
    )
    assert q["labeled"] == 6 and q["abstentions"] == 2
    assert q["coverage"] == study.rate(4, 6)
    assert q["selectiveAccuracy"] == study.rate(2, 4)
    assert q["criticalPrecision"] == q["criticalRecall"] == study.rate(1, 2)
    for k in ("falseAcceptanceRate", "falseRejectionRate", "acceptanceRecall"):
        assert q[k] == study.rate(1, 3)
        assert study.quality([])[k]["value"] is None
    assert (
        study.quality([row("equivalent", "abstain")])["selectiveAccuracy"]["value"]
        is None
    )


@pytest.mark.parametrize(
    "a,b",
    [
        ("500", "5000"),
        ("₹500", "₹5000"),
        ("5.5", "55"),
        (".5 mg", "5 mg"),
        ("15 mg", "50 mg"),
        ("5 mg", "5 Mg"),
        ("10%", "100%"),
        ("+5", "-5"),
        ("नहीं", "हाँ"),
        ("nahi", "mat"),
        ("mat", ""),
        ("go", "do not go"),
        ("nahi nahi", "nahi"),
        ("1/2", "12"),
        ("5 mW", "5 MW"),
        ("5 mA", "5 MA"),
        ("₹४२", "$42"),
        ("10/12/2026", "11/12/2026"),
        ("15:00", "15:01"),
        ("AB-101", "AB-110"),
        ("ID ABC", "ID abc"),
        ("PNR: XYZ", "PNR: XYD"),
        ("1234567890", "1234567891"),
        ("nahi 5 mg", "नहीं 5 Mg"),
        ("nahi 5 mW", "नहीं 5 MW"),
    ],
)
def test_critical(a, b):
    d = analyze(a, b, language="hi-IN")
    assert score(a, b)["errors"] > 0 and d["risks"]
    assert not d["available"] or d["enhancedRef"] != d["enhancedText"]
    assert (d["diagnostic"] or {}).get("score", {}).get("errors") != 0


def test_number_grouping_and_mixed_digits():
    d = analyze("₹१२,३४,५६७", "₹1,234,567")
    assert d["available"] and d["enhancedRef"] == d["enhancedText"]


def test_invariants():
    rng = random.Random(901)
    for _ in range(140):
        a, b = [
            "".join(rng.choices("ह़é\u0301മA५८0.%-।\t /", k=rng.randrange(60)))
            for _ in range(2)
        ]
        assert normalize(normalize(a)) == normalize(a)
        r = score(a, b)
        if a.split():
            assert r == score(a, b)
            assert r["errors"] == r["insert"] + r["delete"] + r["replace"] >= 0
            assert r["wer"] == r["errors"] / len(a.split())
            assert score(a, a)["cer"] == 0
        else:
            assert r is None
    assert score("a", "a b c d")["wer"] > 1
    assert score("a " * 1400, "")["wer"] == 1


def test_offline_spans(monkeypatch):
    monkeypatch.setattr(xlit, "ready", lambda: False)
    d = single(reference="🙂 kal aana", hypothesis="🙂 कल आना", language="hi-IN")
    data = study.Study.model_validate(d)
    row = study.evaluate(data.cases[0])
    assert row["decision"] == "abstain" and row["modelFailure"]
    assert row["spans"]
    for span in row["spans"]:
        for side in ("reference", "hypothesis"):
            if span[side]:
                start, end = span[side]
                assert 0 <= start < end <= len(d["cases"][0][side])
    assert data.model_dump(by_alias=True)["cases"][0]["reference"] == "🙂 kal aana"


def test_private_api(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "db", str(tmp_path / "isolated.db"))
    monkeypatch.setattr(main, "personal", lambda _: True)
    url = "/api/validation/study"
    with TestClient(main.app) as client:
        d = single(notes="private test")
        response = client.post(url, json=d)
        assert response.status_code == 200
        assert "private test" not in response.text and "Give 12" not in response.text
        r = response.json()
        assert r["requests"] == 0 and r["rows"][0]["decision"] == "abstain"
        assert study.comparable(r, dict(r, policy="another"))
        assert not study.comparable(r, dict(r, fingerprint="different"))
        assert not study.comparable(r, dict(r, definition="different"))
        assert client.post(url, json=dict(d, cases=d["cases"] * 101)).status_code == 422
        assert client.post(url, json=dict(d, cases=[])).status_code == 422
        assert client.post(url, json=single(reference="a" * 501)).status_code == 422
        monkeypatch.setattr(main, "personal", lambda _: False)
        assert client.post(url, json=d).status_code == 403
        assert not client.get("/api/config").json()["localStudy"]
        assert client.post(url, json={}).status_code == 403


def test_pilot_is_dry_bound_and_stops_on_first_error(tmp_path, monkeypatch):
    import wave
    from hashlib import sha256

    import httpx

    from . import pilot, provider

    p = tmp_path / "pilot.json"
    target = tmp_path / "results.jsonl"
    plan = json.loads((study.DOCS / "v9-pilot.json").read_bytes())
    for name, value in dict(
        RATE=0.49, LIMITS_VALID=True, BUDGET=0.25, CAP=3, key=lambda: "mock"
    ).items():
        monkeypatch.setattr(provider, name, value)
    attempts = []

    def fail(*args, **kwargs):
        attempts.append(kwargs["data"])
        raise httpx.ConnectError("private provider error")

    monkeypatch.setattr(httpx, "post", fail)
    for i, c in enumerate(plan["clips"]):
        path = tmp_path / (c["id"] + ".wav")
        with wave.open(str(path), "wb") as f:
            f.setparams((1, 2, 16000, 0, "NONE", ""))
            f.writeframes(bytes(320000 - 2 * i))
        c.update(
            reference="mock",
            reviewer="test",
            consentToSarvam=True,
            independentlyReviewed=True,
            sha256=sha256(path.read_bytes()).hexdigest(),
        )

    def check():
        p.write_text(json.dumps(plan), encoding="utf8")
        return pilot.run(p, None)

    with pytest.raises(ValueError):
        check()
    plan["billingVerified"] = True
    plan["clips"][0]["consentToSarvam"] = False
    with pytest.raises(ValueError):
        check()
    plan["clips"][0]["consentToSarvam"] = True
    summary = check()
    assert summary["requests"] == 0 and summary["estimatedINR"] <= 0.245
    with pytest.raises(ValueError):
        pilot.run(p, target, "wrong")
    assert not attempts and not target.exists()
    with pytest.raises(provider.ProviderError, match="Connection failed"):
        pilot.run(p, target, summary["fingerprint"])
    assert attempts == [
        dict(language_code="hi-IN", mode="transcribe", model="saaras:v4")
    ]
    assert not target.read_bytes()


def test_schema_compatibility_and_macro_denominators():
    with pytest.raises(ValueError):
        study.Study.model_validate(single(id="not.compatible"))
    data = study.Study.model_validate(
        single(id="_case", reference="!!!", hypothesis="")
    )
    result = study.report(data)
    macro = result["groups"][0]["macro"]
    assert macro["normalizedWer"]["d"] == 0
    assert macro["strictWer"] == study.rate(1, 1)
