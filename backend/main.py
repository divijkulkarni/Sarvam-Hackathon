import hashlib
import ipaddress
import json
import os
import sqlite3
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager, closing
from pathlib import Path
from threading import Event, Lock, Thread
from time import perf_counter as clock
from time import time

from fastapi import FastAPI, Form, HTTPException, Request, Response, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .audio import inspect, variation, wav
from .metrics import aggregate, boundary, cost, normalize, rtf, score, spans
from .multilingual import VERSION, analyze
from .provider import (
    BUDGET,
    CAP,
    FIXTURE,
    LANG,
    LEVELS,
    LIMITS_VALID,
    MODES,
    RATE,
    Config,
    ProviderError,
    SarvamProvider,
    fixture,
    key,
)


@asynccontextmanager
async def lifetime(app):
    done = Event()

    def clean():
        while not done.wait(10):
            with lock:
                purge()

    worker = Thread(target=clean, daemon=True)
    worker.start()
    try:
        yield
    finally:
        done.set()
        worker.join(1)


app = FastAPI(
    title="VoiceBench AI",
    version="1.1",
    lifespan=lifetime,
    description="Find where speech AI breaks. A multilingual speech AI evaluation platform for benchmarking transcription accuracy, acoustic robustness, code-mixed speech and critical information preservation across Indian languages. Live transcription uses Sarvam AI. Sample runs use illustrative fixtures.",
    contact={
        "name": "Divij Kulkarni",
        "url": "https://github.com/divijkulkarni/Sarvam-Hackathon",
    },
    license_info={"name": "MIT", "identifier": "MIT"},
)
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
)
jobs = {}
pool = ThreadPoolExecutor(2)
lock = Lock()
db = os.getenv("VOICE_DB", "voicebench.db")
provider = SarvamProvider()
starts = []


def personal(req: Request) -> bool:
    # Require a direct local connection. Host headers cannot grant access.
    if any(
        h in req.headers
        for h in ("forwarded", "x-forwarded-for", "x-forwarded-host", "x-real-ip")
    ):
        return False
    mode = os.getenv("VOICE_DEPLOYMENT", "auto")
    if mode == "private-compose" and req.client:
        # Docker bridge addresses are private even with a loopback host binding.
        try:
            return ipaddress.ip_address(req.client.host).is_private
        except ValueError:
            return False
    loopback = {"127.0.0.1", "::1"}
    server = req.scope.get("server")
    return bool(
        mode == "auto"
        and server
        and server[0] in loopback
        and req.client
        and req.client.host in loopback
    )


def ceilings(req: Request):
    if personal(req):
        return CAP, BUDGET
    return (CAP if CAP is not None else 10, BUDGET if BUDGET is not None else 3)


@app.middleware("http")
async def guard(req: Request, call_next):
    if req.headers.get("origin", str(req.base_url).rstrip("/")) != str(
        req.base_url
    ).rstrip("/"):
        return Response(status_code=403)
    if req.method == "POST":
        if (
            not req.headers.get("content-length", "").isdigit()
            or int(req.headers["content-length"]) > 12100000
            or "transfer-encoding" in req.headers
        ):
            return JSONResponse({"detail": "Upload limit is 12 MB"}, 413)
        if not personal(req):
            starts[:] = [s for s in starts if clock() - s < 60]
            if len(starts) >= 90:
                return JSONResponse(
                    {"detail": "Deployment request rate exceeded."}, 429
                )
            starts.append(clock())
    res = await call_next(req)
    res.headers["Cache-Control"] = "no-store"
    return res


@app.exception_handler(RequestValidationError)
async def invalid(req, exc):
    return JSONResponse({"detail": "Check input fields"}, 422)


def query(sql, args=()):
    with closing(sqlite3.connect(db)) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, data TEXT)")
        result = conn.execute(sql, args).fetchall()
        conn.commit()
        return [json.loads(x[0]) for x in result]


@app.get("/api/config")
def config(req: Request = None):
    cap, budget = ceilings(req) if req is not None else (CAP, BUDGET)
    return dict(
        languages=LANG,
        modes=MODES,
        levels=LEVELS,
        configured=bool(key()) and LIMITS_VALID,
        limitsValid=LIMITS_VALID,
        rate=RATE,
        budget=budget,
        cap=cap,
        fixture=FIXTURE,
    )


def decode(file, settings):
    try:
        c = Config.model_validate_json(settings)
    except ValueError:
        raise HTTPException(422, "Check mode, language, keyterms and input lengths.")
    try:
        data = file.file.read(12000001)
        x, meta = inspect(data)
    except Exception as e:
        raise HTTPException(
            422, str(e) if type(e) is ValueError else "Could not decode file"
        )
    if c.start or c.end:
        a, b = int(c.start * 16000), int(c.end * 16000)
        if b > len(x) or b - a < 1600:
            raise HTTPException(422, "Select at least 0.1 seconds within the clip.")
        x, meta = inspect(wav(x[a:b]))
    return c, x, meta


@app.post("/api/inspect")
def preflight(file: UploadFile, settings: str = Form("{}")):
    return decode(file, settings)[2]


@app.post("/api/preview")
def preview(file: UploadFile, settings: str = Form(), label: str = Form()):
    c, x, _ = decode(file, settings)

    if label not in ["Clean"] + LEVELS:
        raise HTTPException(422, "Unknown condition")
    try:
        return Response(
            wav(variation(x, label, c.seed, c.noise)), media_type="audio/wav"
        )
    except Exception:
        raise HTTPException(422, "Cannot generate variation. Check signal level.")


def enrich(row, ref, text, terms):
    if not ref.strip():
        row.update(enhanced=None, risks=[])
        return
    details = analyze(ref, text, terms)
    row.update(details)
    row["enhanced"] = (
        score(details["enhancedRef"], details["enhancedText"])
        if details["available"]
        else None
    )


def profiles(rows, config):
    result = {}
    for profile in ["strict", "enhanced"]:
        mapped = [dict(r, normalized=r.get(profile)) for r in rows]
        summary = aggregate(mapped)
        expected = ["Clean"] + config.levels
        summary["skipped"] = len(expected) - len(rows)
        missing = [dict(label=k) for k in expected[len(rows) :]]
        result[profile] = dict(
            summary=summary, boundary=boundary(mapped + missing, config.limit)
        )
    return result


def execute(j, c, x, start, queued, budget):
    j["queue"] = clock() - queued
    j["state"] = "running"
    for label in ["Clean"] + c.levels:
        if j.get("cancel"):
            break
        j["current"] = label
        row = dict(label=label)
        try:
            t = clock()
            y = variation(x, label, c.seed, c.noise)
            duration = len(y) / 16000
            if duration > 30 or duration <= 0:
                raise ProviderError("Variation outside 30 s limit")
            data = wav(y)
            row.update(seconds=duration, processing=clock() - t)
            if j.get("cancel"):
                break
            if c.source == "Live":
                if (
                    budget is not None
                    and j["estimated"] + cost(duration, RATE) > budget
                ):
                    raise ProviderError("Budget exceeded")
                j["requests"] += 1
                j["estimated"] += cost(duration, RATE)
                t = clock()
                text, lang = provider.transcribe(data, c)
                latency = clock() - t
            else:
                text, lang, latency = fixture(label), None, None
            t = clock()

            def norm(s):
                return normalize(s, c.digits, c.punctuation, c.fillers)

            ref = c.reference if c.mode != "translate" else ""
            enrich(row, ref, text, c.critical)
            row.update(
                spans=spans(score(norm(ref), norm(text)), c.annotations),
                text=text,
                language=lang,
                latency=latency,
                rtf=rtf(latency, duration) if latency is not None else None,
                strict=score(ref, text),
                normalized=score(norm(ref), norm(text)),
                normalizedText=norm(text),
                normalizedRef=norm(ref),
                post=clock() - t,
            )
        except ProviderError as e:
            row["error"] = str(e)
        except Exception:
            row["error"] = "Processing failed. Check the recording."
        j["rows"].append(row)
        if row.get("error") in [
            "Check API key",
            "Access denied",
            "Insufficient credits",
        ] or row.get("error", "").startswith("Rate limited"):
            break
    j["total"] = clock() - start
    j["profiles"] = profiles(j["rows"], c)
    j["summary"] = aggregate(j["rows"])
    j["summary"]["skipped"] = 1 + len(c.levels) - len(j["rows"])
    expected = ["Clean"] + c.levels
    j["boundary"] = boundary(
        j["rows"] + [dict(label=k) for k in expected[len(j["rows"]) :]], c.limit
    )
    state = (
        "cancelled"
        if j.get("cancel")
        else "failed"
        if not j["summary"]["success"]
        else "partial"
        if j["summary"]["failed"]
        else "complete"
    )
    saved = json.loads(json.dumps(j))
    saved["state"] = state
    if not c.retain:
        for k in ["reference", "terms", "critical", "fillers", "accent", "annotations"]:
            saved["config"].pop(k, None)
        for r in saved["rows"]:
            for k in [
                "text",
                "normalizedText",
                "normalizedRef",
                "spans",
                "enhancedText",
                "enhancedRef",
                "entities",
            ]:
                r.pop(k, None)
            r["riskCount"] = len(r.pop("risks", []))
            for k in ["normalized", "strict", "enhanced"]:
                if r.get(k):
                    r[k].pop("alignment", None)
    try:
        query("INSERT INTO runs VALUES(?,?)", (j["id"], json.dumps(saved)))
    except sqlite3.Error:
        j["warning"] = "History could not be saved."
    j["state"] = state
    j["finished"] = time()


@app.post("/api/runs")
def create(req: Request, file: UploadFile, settings: str = Form()):
    start = clock()
    c, x, meta = decode(file, settings)
    duration = meta["seconds"]
    seconds = duration + sum(
        duration / (float(label[:-1]) if label.endswith("x") else 1)
        for label in c.levels
    )
    if any(
        duration / float(label[:-1]) > 30 for label in c.levels if label.endswith("x")
    ):
        raise HTTPException(422, "Slow variation exceeds 30 seconds. Trim first.")
    cap, budget = ceilings(req)
    if c.source == "Live":
        if not LIMITS_VALID:
            raise HTTPException(503, "Check budget, rate and timeout configuration")
        if not c.approve:
            raise HTTPException(400, "Confirm paid run")
        if not key():
            raise HTTPException(400, "Configure SARVAM_API_KEY in .env and restart.")
        if (budget is not None and cost(seconds, RATE) > budget) or (
            cap is not None and len(c.levels) + 1 > cap
        ):
            raise HTTPException(400, "Reduce conditions to fit the run budget.")
    digest = hashlib.sha256(x.tobytes() + c.model_dump_json().encode()).hexdigest()
    with lock:
        purge()
        active = [j for j in jobs.values() if "finished" not in j]
        for j in active:
            if j["digest"] == digest:
                return {"id": j["id"]}
        if len(active) >= 4:
            raise HTTPException(429, "Queue full")
        uid = uuid.uuid4().hex
        jobs[uid] = dict(
            id=uid,
            digest=digest,
            version="1.1",
            normalizationVersion=VERSION,
            evaluationMode="normalized",
            pairing=hashlib.sha256(
                x.tobytes()
                + json.dumps(
                    [
                        c.source,
                        c.reference,
                        c.levels,
                        c.noise,
                        c.seed,
                        c.digits,
                        c.punctuation,
                        c.fillers,
                        c.critical,
                        c.annotations,
                    ]
                ).encode()
            ).hexdigest(),
            created=time(),
            config=c.model_dump(),
            meta=meta,
            preflight=clock() - start,
            state="queued",
            rows=[],
            requests=0,
            estimated=0,
            rate=RATE,
        )
        pool.submit(execute, jobs[uid], c, x, start, clock(), budget)
    return {"id": uid}


def purge():
    for k, j in list(jobs.items()):
        if time() - j.get("finished", time()) > 600:
            jobs.pop(k, None)


@app.get("/api/runs")
def history():
    return query("SELECT data FROM runs ORDER BY rowid DESC LIMIT 100")


@app.get("/api/runs/{uid}")
def get(uid: str):
    with lock:
        purge()
        if uid in jobs:
            return jobs[uid]
    rows = query("SELECT data FROM runs WHERE id=?", (uid,))
    if not rows:
        raise HTTPException(404, "Run missing")
    return rows[0]


@app.post("/api/runs/{uid}/cancel")
def cancel(uid: str):
    j = jobs.get(uid)
    if not j:
        raise HTTPException(404, "Run missing")
    if "finished" in j:
        return "Already finished"
    j["cancel"] = True
    return "Cancellation requested"


@app.delete("/api/runs/{uid}")
def remove(uid: str):
    if uid in jobs and "finished" not in jobs[uid]:
        jobs[uid]["cancel"] = True
        return "Cancellation requested"
    if uid not in jobs and not query("SELECT data FROM runs WHERE id=?", (uid,)):
        raise HTTPException(404, "Run missing")
    jobs.pop(uid, None)
    query("DELETE FROM runs WHERE id=?", (uid,))
    return "Deleted"


@app.get("/api/demo")
def demo():
    c = Config(
        reference=FIXTURE,
        name="Hinglish example",
        critical="Pune,Mumbai,fifteen hundred",
        levels=["20 dB", "10 dB", "5 dB"],
    )
    rows = []
    for label in ["Clean"] + c.levels:
        text = fixture(label)
        rows.append(
            dict(
                label=label,
                text=text,
                normalizedRef=normalize(FIXTURE),
                normalizedText=normalize(text),
                strict=score(FIXTURE, text),
                normalized=score(normalize(FIXTURE), normalize(text)),
                latency=None,
            )
        )
        enrich(rows[-1], FIXTURE, text, c.critical)
    return dict(
        normalizationVersion=VERSION,
        evaluationMode="normalized",
        profiles=profiles(rows, c),
        id="example",
        config=c.model_dump(),
        rows=rows,
        summary=dict(aggregate(rows), skipped=0),
        boundary=boundary(rows, c.limit),
        requests=0,
        estimated=0,
        state="illustration",
    )


dist = Path(__file__).resolve().parents[1] / "frontend/dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))
