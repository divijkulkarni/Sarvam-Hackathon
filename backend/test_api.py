import json
import time

import httpx
import numpy as np
import pytest
from fastapi.testclient import TestClient

from . import main
from .audio import wav
from .provider import Config, ProviderError, SarvamProvider


def test_workflow(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "db", str(tmp_path / "test.db"))
    client = TestClient(
        main.app, base_url="http://127.0.0.1:8765", client=("127.0.0.1", 1234)
    )
    files = {"file": ("x.wav", wav(np.sin(np.arange(8000)) * 0.2))}

    def post(**kw):
        return client.post("/api/runs", files=files, data={"settings": json.dumps(kw)})

    monkeypatch.setattr(main, "key", lambda: "")
    assert post(source="Live", approve=True).status_code == 400
    assert (
        client.post("/api/inspect", files={"file": ("a.wav", b"bad")}).status_code
        == 422
    )
    monkeypatch.setattr(main, "key", lambda: "test")

    def fake(*args):
        time.sleep(0.15)
        return "hello", "en-IN"

    monkeypatch.setattr(main.provider, "transcribe", fake)
    for cancel in [False, True]:
        uid = post(
            source="Live", approve=True, reference="hello", levels=["5 dB"]
        ).json()["id"]
        url = "/api/runs/" + uid
        if cancel:
            client.delete(url)
        for _ in range(100):
            j = client.get(url).json()
            if "finished" in j:
                break
            time.sleep(0.03)
        assert j["state"] == ("cancelled" if cancel else "complete")
        if not cancel:
            assert j["summary"]["micro"] == 0
        assert "hello" not in client.get("/api/runs").text
        client.delete(url)
        assert client.get(url).status_code == 404


@pytest.mark.parametrize("code", [200, 401, 429, 503])
def test_parse(code, monkeypatch):
    monkeypatch.setattr(
        httpx, "post", lambda *a, **kw: httpx.Response(code, json={"transcript": "a"})
    )
    if code == 200:
        assert SarvamProvider().transcribe(b"", Config())[0] == "a"
    else:
        with pytest.raises(ProviderError):
            SarvamProvider().transcribe(b"", Config())
