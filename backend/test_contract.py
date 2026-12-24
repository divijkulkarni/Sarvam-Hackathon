import json
import sqlite3
import time

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient

from . import main, provider
from .audio import wav


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "db", str(tmp_path / "qa.db"))
    monkeypatch.setattr(main, "jobs", {})
    monkeypatch.setattr(main, "starts", [])
    monkeypatch.setattr(main, "key", lambda: "local-test")
    monkeypatch.setattr(provider, "key", lambda: "local-test")
    with TestClient(main.app) as c:
        yield c


def post(c, path="runs", **opts):
    return c.post(
        "/api/" + path,
        files={
            "file": ("test.bin", wav(np.ones(16000) * 0.02), "application/octet-stream")
        },
        data={"settings": json.dumps(opts), "label": "Clean"},
    )


def wait(c, r):
    assert r.status_code == 200
    for _ in range(200):
        j = c.get("/api/runs/" + r.json()["id"]).json()
        if "finished" in j:
            return j
        time.sleep(0.015)
    pytest.fail("worker timeout")


@pytest.mark.parametrize(
    "status", [200, 400, 401, 402, 403, 422, 429, 500, 503, 504, 0, -1, -2]
)
def test_http(client, monkeypatch, status):
    calls = []

    def stub(url, **kw):
        calls.append(kw)
        if status == 0:
            raise httpx.ReadTimeout("private")
        if status == -1:
            raise httpx.ConnectError("private")
        if status == -2:
            return httpx.Response(200, json={"transcript": 123})
        return httpx.Response(
            status,
            json={"transcript": "नमस्ते", "language_code": "hi-IN"},
            headers={"Retry-After": "8"},
        )

    monkeypatch.setattr(httpx, "post", stub)
    j = wait(
        client,
        post(
            client, source="Live", approve=True, reference="नमस्ते", terms="Pune, Delhi"
        ),
    )
    assert len(calls) == (2 if status == -1 else 1)
    assert json.loads(calls[0]["data"]["keyterms"]) == ["Pune", "Delhi"]
    assert calls[0]["headers"]["api-subscription-key"] == "local-test"
    assert "local-test" not in str(j) and "private" not in str(j)
    row = j["rows"][0]
    if status == 200:
        assert row["language"] == "hi-IN" and j["summary"]["micro"] == 0
    else:
        assert (
            "error" in row
            and j["summary"]["micro"] is None
            and j["summary"]["failed"] == 1
        )
    if status == 429:
        assert "8" in row["error"]


def test_routes(client):
    assert client.get("/openapi.json").status_code == 200
    assert client.get("/api/config").json()["configured"]
    assert client.get("/api/runs").json() == []
    for path in ["inspect", "preview", "runs"]:
        assert client.post("/api/" + path).status_code == 422
        assert post(client, path, language="invalid").status_code == 422
    assert post(client, "inspect").json()["seconds"] == 1
    assert post(client, "preview", start=0.2, end=0.8).content[:4] == b"RIFF"
    assert client.get("/api/runs/missing").status_code == 404
    assert client.delete("/api/runs/missing").status_code == 404


@pytest.mark.parametrize(
    "opts", [{"start": 0.8, "end": 0.2}, {"end": 2}, {"start": 0.4}, {"end": 0.01}]
)
def test_trim(client, opts):
    assert post(client, "preview", **opts).status_code == 422


def test_jobs(client, monkeypatch):
    calls = []

    def stub(*args):
        calls.append(1)
        time.sleep(0.4)
        if len(calls) == 2:
            raise provider.ProviderError("Access denied")
        return "private token", "mr-IN"

    monkeypatch.setattr(main.provider, "transcribe", stub)
    opts = dict(
        source="Live",
        approve=True,
        levels=["20 dB", "10 dB"],
        reference="private token",
        critical="private",
    )
    r = post(client, **opts)
    assert post(client, **opts).json() == r.json()
    j = wait(client, r)
    assert (
        j["summary"]["success"]
        == j["summary"]["failed"]
        == j["summary"]["skipped"]
        == 1
    )
    assert "private" not in client.get("/api/runs").text
    main.jobs.clear()
    url = "/api/runs/" + j["id"]
    assert client.get(url).json()["summary"] == j["summary"]
    other = wait(client, post(client, retain=True, reference="मराठी"))
    assert client.delete(url).status_code == 200
    assert client.get("/api/runs").json()[0]["config"]["reference"] == "मराठी"
    with pytest.raises(sqlite3.IntegrityError):
        main.query("insert into runs values(?,?)", (other["id"], "{}"))
    assert len(client.get("/api/runs").json()) == 1


def test_unscored(client):
    for opts in [{}, {"mode": "translate", "reference": "hello"}]:
        j = wait(client, post(client, **opts))
        assert j["summary"]["unscored"] == 1 and j["summary"]["micro"] is None
        assert j["requests"] == 0 and j["rows"][0]["latency"] is None


def test_bounds(client, monkeypatch):
    monkeypatch.setattr(main, "BUDGET", 0.001)
    assert post(client, source="Live", approve=True).status_code == 400
    assert post(client, terms="x" * 65).status_code == 422
    assert post(client, model="saaras:v3", terms="x").status_code == 422
    assert post(client, source="Live", approve="yes").status_code == 422
    assert (
        post(client, source="Live", approve=True, levels=["10 dB"], seed=-1).status_code
        == 422
    )


@pytest.mark.parametrize(
    "k,v",
    [
        ("MAX_INR", "NaN"),
        ("MAX_REQUESTS", "abc"),
        ("TIMEOUT", "-1"),
        ("RATE_INR", "inf"),
    ],
)
def test_config(monkeypatch, k, v):
    monkeypatch.setenv(k, v)
    assert provider.limits()[-1] is False


def test_expiry_cancel(client):
    j = wait(client, post(client))
    url = "/api/runs/" + j["id"]
    assert client.post(url + "/cancel", json={}).json() == "Already finished"
    assert client.get(url).status_code == 200
    main.jobs[j["id"]]["finished"] -= 610
    main.purge()
    assert not main.jobs and "text" not in client.get(url).json()["rows"][0]


def test_invalid_speed(client):
    res = client.post(
        "/api/runs",
        files={"file": ("test.wav", wav(np.ones(400000) * 0.02))},
        data={"settings": json.dumps({"levels": ["0.75x"]})},
    )
    assert res.status_code == 422


def test_store_failure(client, monkeypatch):
    def fail(*args):
        raise sqlite3.OperationalError()

    monkeypatch.setattr(main, "query", fail)
    j = wait(client, post(client))
    assert j["warning"] == "History could not be saved."


def test_recovery(client, monkeypatch):
    def stub(*args):
        raise provider.ProviderError("Connection failed")

    monkeypatch.setattr(main.provider, "transcribe", stub)
    failed = wait(client, post(client, source="Live", approve=True))
    assert failed["state"] == "failed" and failed["summary"]["micro"] is None
    monkeypatch.setattr(main.provider, "transcribe", lambda *args: ("ok", "en-IN"))
    recovered = wait(client, post(client, source="Live", approve=True, reference="ok"))
    assert recovered["state"] == "complete" and recovered["summary"]["micro"] == 0


def test_rate_guard(client, monkeypatch):
    monkeypatch.setattr(main, "starts", [time.perf_counter()] * 90)
    assert post(client, "inspect").status_code == 429


@pytest.mark.parametrize("retain", [True, False])
def test_profile_storage(client, monkeypatch, retain):
    raw = "दोन हजार रुपये"
    monkeypatch.setattr(main.provider, "transcribe", lambda *_: ("₹2000", "mr-IN"))
    j = wait(
        client, post(client, source="Live", approve=True, reference=raw, retain=retain)
    )
    assert (
        j["summary"]["micro"] > 0 and j["profiles"]["enhanced"]["summary"]["micro"] == 0
    )
    assert j["rows"][0]["text"] == "₹2000" and j["config"]["reference"] == raw
    saved = client.get("/api/runs").json()[0]
    assert ("entities" in saved["rows"][0]) == retain
    assert ("alignment" in saved["rows"][0]["enhanced"]) == retain
    if not retain:
        assert "2000" not in str(saved["rows"]) and raw not in str(saved)
    legacy = dict(saved, id="old", summary={"micro": 0.123})
    del legacy["profiles"], legacy["normalizationVersion"]
    main.query("INSERT INTO runs VALUES(?,?)", ("old", json.dumps(legacy)))
    assert client.get("/api/runs/old").json() == legacy
