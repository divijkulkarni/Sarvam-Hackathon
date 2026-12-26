"""Explicit synthetic speech experiment. Dry by default, no history writes."""

import argparse
import base64
import hashlib
import io
import json
import math
import os
import signal
import time
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event, Lock
from uuid import uuid4

import httpx

from . import provider
from .validation import VERSION, Fixtures, evaluate

LANG = "bn en gu hi kn ml mr od pa ta te".split()
TTS = "bulbul:v4-flash"
STT = "saaras:v4"
RATE = max(0.49, provider.RATE)


def plan(c):
    if c.language.split("-")[0] not in LANG:
        raise ValueError("Unsupported speech language")
    return {"tts": len(c.reference) * 0.002, "stt": RATE * 0.5}


class Stop(Exception):
    pass


class Run:
    def __init__(self, limit=0.5, timeout=30, retries=0, cache=None):
        if (
            not math.isfinite(limit)
            or limit <= 0
            or not 0 < timeout <= 120
            or not 0 <= retries <= 3
        ):
            raise ValueError("Invalid limits")
        self.limit = (
            min(limit, provider.BUDGET) if provider.BUDGET is not None else limit
        )
        self.timeout, self.retries, self.cache = timeout, retries, cache
        self.cancel = Event()
        self.lock = Lock()
        self.events = []
        self.spent = 0
        self.hits = 0
        if cache:
            cache.mkdir(parents=True, exist_ok=True)

    def call(self, c, stage, cost, **kwargs):
        for attempt in range(self.retries + 1):
            if self.cancel.is_set():
                raise Stop("Cancelled")
            if not provider.LIMITS_VALID or not provider.key():
                raise Stop("Check key and limits")
            with self.lock:
                if self.spent + cost > self.limit or (
                    provider.CAP is not None and len(self.events) >= provider.CAP
                ):
                    raise Stop("Run limit")
                self.spent += cost
                event = dict(
                    id=c.id, stage=stage, estimatedINR=cost, status="interrupted"
                )
                self.events.append(event)
            start = time.perf_counter()
            endpoint = "text-to-speech" if stage == "tts" else "speech-to-text"
            try:
                r = httpx.post(
                    "https://api.sarvam.ai/" + endpoint,
                    headers={"api-subscription-key": provider.key()},
                    timeout=self.timeout,
                    **kwargs,
                )
                event["status"] = r.status_code
            except httpx.HTTPError:
                raise Stop(
                    "Network interruption. Check usage before resuming."
                ) from None
            finally:
                event["seconds"] = round(time.perf_counter() - start, 3)
            if r.status_code == 200:
                return r.json()
            if r.status_code != 429 or attempt == self.retries:
                raise Stop(
                    {402: "Insufficient credits", 429: "Rate limited"}.get(
                        r.status_code, "Provider HTTP " + str(r.status_code)
                    )
                )
            try:
                delay = float(r.headers.get("retry-after", 2**attempt))
            except ValueError:
                raise Stop("Rate limited. Resume later.") from None
            if not 0 <= delay <= 60:
                raise Stop("Rate limited. Resume later.")
            self.cancel.wait(max(1, delay))
        raise Stop("Retry limit")

    def cached(self, key, fn):
        if not self.cache:
            return fn()
        path = self.cache / key
        if path.exists():
            with self.lock:
                self.hits += 1
            return path.read_bytes()
        data = fn()
        tmp = path.with_suffix("." + uuid4().hex)
        tmp.write_bytes(data)
        tmp.replace(path)
        return data

    def one(self, c):
        result = dict(
            id=c.id, category=c.category, language=c.language, source=c.source
        )
        try:
            prices = plan(c)
            payload = dict(
                text=c.reference,
                language_code=c.language,
                model=TTS,
                output_audio_codec="wav",
                speech_sample_rate=16000,
            )
            digest = hashlib.sha256(json.dumps(payload).encode()).hexdigest()

            def synth():
                body = self.call(c, "tts", prices["tts"], json=payload)
                if len(body["audios"]) != 1:
                    raise Stop("Expected one clip")
                return base64.b64decode(body["audios"][0], validate=True)

            audio = self.cached(digest + ".wav", synth)
            with wave.open(io.BytesIO(audio)) as f:
                duration = f.getnframes() / f.getframerate()
            if not 0 < duration <= 30:
                raise Stop("Clip outside 30 second window")
            result["seconds"] = duration
            data = dict(language_code=c.language, model=STT, mode="transcribe")

            def recognize():
                body = self.call(
                    c,
                    "stt",
                    duration * RATE / 60,
                    data=data,
                    files={"file": ("clip.wav", audio, "audio/wav")},
                )
                return body["transcript"].encode()

            transcript = self.cached(
                hashlib.sha256(audio + json.dumps(data).encode()).hexdigest() + ".txt",
                recognize,
            ).decode()
            example = c.model_copy(
                update=dict(
                    hypothesis=transcript,
                    relationship="review",
                    expectedErrors=None,
                    expectedCritical=[],
                    validation="synthetic round trip",
                )
            )
            result["evaluation"] = evaluate(example)
        except Stop as exc:
            result["error"] = str(exc)
        except Exception:
            result["error"] = (
                "Invalid input, cache, provider output or evaluation failure"
            )
        return result

    def report(self, rows):
        return dict(
            policy=VERSION,
            synthetic=True,
            groundTruth=False,
            tts=TTS,
            stt=STT,
            limitINR=self.limit,
            estimatedINR=self.spent,
            requests=len(self.events),
            events=self.events,
            cacheHits=self.hits,
            rows=rows,
        )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("fixtures", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--live", action="store_true")
    p.add_argument("--retain-synthetic", action="store_true")
    p.add_argument("--workers", type=int, default=1, choices=range(1, 5))
    p.add_argument("--max-inr", type=float, default=0.5)
    p.add_argument("--timeout", type=float, default=30)
    p.add_argument("--retries", type=int, default=0)
    args = p.parse_args()
    cases = Fixtures.model_validate_json(args.fixtures.read_bytes()).cases
    estimate = sum(sum(plan(c).values()) for c in cases) * (1 + args.retries)
    cache = (
        Path(os.getenv("LOCALAPPDATA", Path.home())) / "VoiceBenchSynthetic" / "v8"
        if args.live and args.retain_synthetic
        else None
    )
    run = Run(args.max_inr, args.timeout, args.retries, cache)
    if args.output.exists():
        p.error("Choose a new output path")
    rows = []
    if args.live:
        if estimate > run.limit:
            p.error("Worst estimated spend exceeds cap")
        signal.signal(signal.SIGINT, lambda *_: run.cancel.set())
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            rows = list(pool.map(run.one, cases))
    report = run.report(rows)
    report.update(
        dryRun=not args.live,
        plannedRequests=2 * len(cases) * (1 + args.retries),
        plannedINR=estimate,
    )
    with args.output.open("x", encoding="utf8") as f:
        json.dump(report, f, indent=2)
    print(
        report["plannedRequests"],
        "planned",
        estimate,
        "INR ceiling estimate",
        report["requests"],
        "attempted",
        sum("error" in r for r in rows),
        "failed",
    )
    if any("error" in r for r in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
