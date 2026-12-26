import json

import numpy as np
from fastapi.testclient import TestClient

from . import main
from .audio import wav


def test_limits(monkeypatch):
    c = TestClient(main.app)
    monkeypatch.setattr(main, "key", lambda: "offline")
    monkeypatch.setattr(main, "CAP", 1)
    f = {"file": ("test.wav", wav(np.ones(4000) * 0.1))}
    for opts in [
        dict(approve=False),
        dict(approve=True, levels=["5 dB"]),
        dict(approve=True, mode="invalid"),
    ]:
        assert c.post(
            "/api/runs",
            files=f,
            data={"settings": json.dumps(dict(source="Live", **opts))},
        ).status_code in [400, 422]
    assert (
        c.post(
            "/api/inspect", files=f, headers={"origin": "https://example.org"}
        ).status_code
        == 403
    )
    assert c.get("/api/demo").json()["requests"] == 0
