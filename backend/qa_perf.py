"""Isolated, offline performance and persistence smoke test. Run as a module."""

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from statistics import mean

import httpx
import numpy as np
from fastapi.testclient import TestClient

from . import main
from .audio import convert, inspect, variation, wav
from .metrics import score

clock = time.perf_counter


def measure(fn, n=5):
    times = []
    for _ in range(n):
        t = clock()
        fn()
        times.append((clock() - t) * 1000)
    return round(mean(times), 3)


def run():
    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / "isolated.db"
        main.db = str(db)
        client = TestClient(main.app)
        x = np.sin(np.arange(128000) * 0.1) * 0.12
        raw = wav(x)

        def one():
            res = client.post(
                "/api/runs",
                files={"file": ("fixture.wav", raw)},
                data={
                    "settings": json.dumps(
                        dict(
                            reference="Kal morning meri meeting",
                            levels=["20 dB", "10 dB", "5 dB"],
                        )
                    )
                },
            )
            res.raise_for_status()
            key = res.json()["id"]
            for _ in range(500):
                j = client.get("/api/runs/" + key).json()
                if "finished" in j:
                    assert j["requests"] == 0 and j["summary"]["success"] == 4
                    return j
                time.sleep(0.01)
            raise RuntimeError("timeout")

        output = dict(
            decode_ms=measure(lambda: convert(raw)),
            inspect_ms=measure(lambda: inspect(raw)),
            pink_ms=measure(lambda: variation(x, "10 dB", 42, "Pink")),
            score_ms=measure(
                lambda: score("hello world " * 20, "hello india " * 20), 100
            ),
            runs=[],
        )
        for n in [1, 5, 10, 25]:
            t = clock()
            cpu = time.process_time()
            for _ in range(n):
                j = one()
            output["runs"].append(
                dict(
                    n=n,
                    wall=round(clock() - t, 3),
                    cpu=round(time.process_time() - cpu, 3),
                    threads=threading.active_count(),
                    db_bytes=db.stat().st_size,
                )
            )
        output["history_ms"] = measure(main.history)
        output["report_ms"] = measure(lambda: json.dumps(j), 50)
        if sys.platform == "win32":
            output["rss_bytes"] = int(
                subprocess.check_output(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-Command",
                        f"(Get-Process -Id {os.getpid()}).WorkingSet64",
                    ]
                )
            )
        assert len(main.history()) == 41
        env = dict(os.environ, VOICE_DB=str(db), SARVAM_API_KEY="")
        for _ in range(2):
            t = clock()
            p = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "uvicorn",
                    "backend.main:app",
                    "--port",
                    "18861",
                ],
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                with httpx.Client(base_url="http://127.0.0.1:18861", timeout=3) as c:
                    for i in range(100):
                        try:
                            assert p.poll() is None
                            assert (
                                c.get("/api/runs/" + j["id"]).json()["summary"]
                                == j["summary"]
                            )
                            break
                        except httpx.ConnectError:
                            time.sleep(0.03)
                    else:
                        raise RuntimeError("startup")
                    output.setdefault("restart_s", []).append(round(clock() - t, 3))
                    assert c.get("/").status_code == 200
            finally:
                p.terminate()
                p.wait(10)
        print(json.dumps(output))
        Path("perf.json").write_text(json.dumps(output, indent=2))


if __name__ == "__main__":
    run()
