"""Instrument only in a dedicated offline benchmark process."""

import json
from functools import wraps
from time import perf_counter
from unittest.mock import patch

from . import xlit
from .hybrid_evaluator import local


def measure(root, rows):
    model_seconds = 0

    def timed(fn):
        @wraps(fn)
        def inner(*args, **kwargs):
            nonlocal model_seconds
            start = perf_counter()
            try:
                return fn(*args, **kwargs)
            finally:
                model_seconds += perf_counter() - start

        return inner

    if not xlit.ready():
        raise RuntimeError("Pinned model unavailable")
    path = root / "local.jsonl"
    done = (
        {
            json.loads(line)["id"]
            for line in path.read_text(encoding="utf8").splitlines()
        }
        if path.exists()
        else set()
    )
    with (
        patch.object(xlit, "propose", timed(xlit.propose)),
        patch.object(xlit, "alternatives", timed(xlit.alternatives)),
        path.open("a", encoding="utf8") as out,
    ):
        for i, r in enumerate(rows):
            if r["id"] in done:
                continue
            model_seconds = 0
            start = perf_counter()
            result = local(r["ref"], r["hyp"], r["lang"] + "-IN")
            elapsed = perf_counter() - start
            d = result["v9"]["diagnostic"] or {}
            rec = dict(
                id=r["id"],
                ms=elapsed * 1000,
                xlitMs=model_seconds * 1000,
                otherMs=(elapsed - model_seconds) * 1000,
                fields=result["protected"],
                ready=d.get("modelReady"),
                differences=d.get("differences"),
                mismatch=result["v9"]["scriptMismatch"],
                experimental=(d.get("score") or {}).get("wer"),
            )
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out.flush()
            if i % 100 == 0:
                print(i, flush=True)
