"""Explicit opt-in. Sends exactly one clean clip. Never run in CI."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

from fastapi.testclient import TestClient

from . import main


def run():
    if sys.argv[1:] != ["--confirm-paid"]:
        raise SystemExit("Pass --confirm-paid to authorize one live transcription.")
    clip = Path("sample.wav")
    if not clip.is_file() or not main.key():
        raise SystemExit("Missing local recording or backend key")
    with TemporaryDirectory() as td, TestClient(main.app) as c:
        main.db = str(Path(td) / "qa.db")
        res = c.post(
            "/api/runs",
            files={"file": ("clip.wav", clip.read_bytes())},
            data={"settings": json.dumps(dict(source="Live", approve=True))},
        )
        res.raise_for_status()
        for _ in range(600):
            job = c.get("/api/runs/" + res.json()["id"]).json()
            if "finished" in job:
                if job["state"] != "complete" or job["requests"] != 1:
                    raise SystemExit(
                        "Live run failed. Check provider usage before retrying."
                    )
                print(
                    "One request completed. Seconds, latency, estimated INR:",
                    job["rows"][0]["seconds"],
                    job["rows"][0]["latency"],
                    job["estimated"],
                )
                return
            sleep(0.25)
        raise SystemExit("Polling timed out. Verify billing before retrying.")


if __name__ == "__main__":
    run()
