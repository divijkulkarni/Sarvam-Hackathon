import asyncio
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

from . import hybrid_evaluator, hybrid_fields, study, synthetic, validation, xlit
from .audio import inspect, variation, wav
from .metrics import aggregate, boundary, cost, matches, normalize, rtf, score, spans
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
    stt_attempts,
)
from .routing import CAPABILITIES
from .surface import review as surface_review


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
    description="Find where speech AI breaks. VoiceBench AI is a speech recognition evaluation and robustness benchmarking platform focused on Hindi and Marathi, including Romanized and English code-mixed speech. It helps identify transcription errors, investigate cross-script differences, detect potential critical meaning changes and measure recognition behavior under controlled audio conditions. Live transcription uses Sarvam AI. Sample runs use illustrative fixtures.",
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
    if (
        req.url.path.startswith("/api/runs/")
        or (req.url.path == "/api/runs" and req.method == "GET")
    ) and not personal(req):
        return JSONResponse({"detail": "Personal deployment required"}, 403)
    if req.method == "POST":
        if req.url.path.rstrip("/") == "/api/validation/study" and not personal(req):
            return Response(status_code=403)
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
        return result


@app.get("/api/config")
def config(req: Request = None):
    cap, budget = ceilings(req) if req is not None else (CAP, BUDGET)
    return dict(
        languages=LANG,
        localStudy=bool(req is not None and personal(req)),
        capabilities=CAPABILITIES,
        normalizationVersion=VERSION,
        modelRevision=xlit.REVISION,
        modelInstalled=xlit.ready(),
        modes=MODES,
        levels=LEVELS,
        configured=bool(key()) and LIMITS_VALID,
        limitsValid=LIMITS_VALID,
        rate=RATE,
        budget=budget,
        cap=cap,
        fixture=FIXTURE,
    )


def parse_settings(settings):
    try:
        return Config.model_validate_json(settings)
    except ValueError:
        raise HTTPException(422, "Check mode, language, keyterms and input lengths.")


def decode(file, settings, *, run=False):
    c = parse_settings(settings)
    if run and c.source == "Sample":
        if file is not None or c.start or c.end:
            raise HTTPException(
                422,
                "Sample is a text demo only. Remove audio or explicitly select Live.",
            )
        return c, None, dict(seconds=0, illustrative=True)
    if file is None:
        raise HTTPException(422, "Live transcription requires audio.")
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


def enrich(row, ref, text, terms, language="unknown", detected=None):
    if not ref.strip():
        row.update(
            enhanced=None,
            risks=[],
            semanticCoverage="unsupported",
            processingMode="missing reference",
            available=False,
            diagnostic=None,
        )
        return
    try:
        details = analyze(ref, text, terms, language, detected, diagnostics=True)
    except Exception:
        row.update(
            enhanced=None,
            risks=[],
            semanticCoverage="unsupported",
            processingMode="review",
            available=False,
            diagnostic=None,
            warnings=["Enhanced processing failed. Review lexical scores."],
        )
        return
    row.update(details)
    route = detected if language == "unknown" else language
    if details["semanticCoverage"] != "unsupported":
        try:
            fields = hybrid_fields.compare(ref, text, route or "unknown")
            row.update(hybrid_evaluator.review_risks(details, fields, terms))
            row["contextReview"] = surface_review(
                ref, text, route, fields, details.get("diagnostic"), row["risks"]
            )
        except (ValueError, ArithmeticError):
            row["warnings"].append("Local checks incomplete. Showing V9 warnings.")
    row["enhanced"] = (
        score(details["enhancedRef"], details["enhancedText"])
        if details["available"]
        else None
    )


def match_rates(row, ref):
    row["matches"] = {
        "strict": matches(ref, row["text"], row["strict"]),
        "normalized": matches(
            row["normalizedRef"], row["normalizedText"], row["normalized"]
        ),
        "enhanced": matches(
            row.get("enhancedRef"), row.get("enhancedText"), row.get("enhanced")
        ),
    }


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
    # Never pool model estimates with canonical scores or apply authoritative thresholds.
    estimates = [
        r["diagnostic"]["score"]
        for r in rows
        if (r.get("diagnostic") or {}).get("score")
    ]
    if estimates:
        words = sum(e["referenceWords"] for e in estimates)
        chars = sum(e["romanizedCharacters"] for e in estimates)
        result["enhanced"]["estimate"] = dict(
            experimental=True,
            method=estimates[0]["method"],
            rows=len(estimates),
            expected=len(expected),
            wer=sum(e["errors"] for e in estimates) / words,
            cer=sum(e["characterErrors"] for e in estimates) / chars if chars else None,
            referenceWords=words,
            referenceCharacters=chars,
            projection="Roman"
            if all(e["projection"] == "Roman" for e in estimates)
            else "mixed script",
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
            if c.source == "Live":
                t = clock()
                y = variation(x, label, c.seed, c.noise)
                duration = len(y) / 16000
                if duration > 30 or duration <= 0:
                    raise ProviderError("Variation outside 30 s limit")
                data = wav(y)
                row.update(seconds=duration, processing=clock() - t)
                if j.get("cancel"):
                    break
                if (
                    budget is not None
                    and j["estimated"] + cost(duration, RATE) > budget
                ):
                    raise ProviderError("Budget exceeded")
                j["requests"] += 1
                j["estimated"] += cost(duration, RATE)
                t = clock()
                token = stt_attempts.set(0)
                try:
                    text, lang = provider.transcribe(data, c)
                finally:
                    row["attempts"] = stt_attempts.get()
                    j["attempts"] += row["attempts"]
                    stt_attempts.reset(token)
                latency = clock() - t
            else:
                text, lang, latency = fixture(label), None, None
            t = clock()

            def norm(s):
                return normalize(s, c.digits, c.punctuation, c.fillers)

            ref = c.reference if c.mode != "translate" else ""
            enrich(row, ref, text, c.critical, c.language, lang)
            if not text.strip():
                row["emptyTranscript"] = True
                row.setdefault("warnings", []).append(
                    "Empty transcript. Check for silence or missing speech. All reference words count as deletions."
                )
            normalized_ref, normalized_text = norm(ref), norm(text)
            lexical = score(normalized_ref, normalized_text)
            row.update(
                spans=spans(lexical, c.annotations),
                text=text,
                language=lang,
                latency=latency,
                rtf=rtf(latency, duration) if latency is not None else None,
                strict=score(ref, text),
                normalized=lexical,
                normalizedText=normalized_text,
                normalizedRef=normalized_ref,
                post=clock() - t,
            )
            match_rates(row, ref)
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
            if r.get("contextReview"):
                r["contextReview"].pop("columns", None)
            if r.get("diagnostic"):
                for field in ("spans", "columns"):
                    r["diagnostic"].pop(field, None)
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
def create(req: Request, file: UploadFile | None = None, settings: str = Form()):
    start = clock()
    c, x, meta = decode(file, settings, run=True)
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
    if not personal(req):
        raise HTTPException(403, "Run history requires a personal deployment")
    payload = x.tobytes() if x is not None else b"illustrative-text"
    digest = hashlib.sha256(payload + c.model_dump_json().encode()).hexdigest()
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
            simulation=c.source == "Sample",
            version="1.1",
            normalizationVersion=VERSION,
            modelRevision=xlit.REVISION,
            evaluationMode="normalized",
            pairing=hashlib.sha256(
                payload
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
            attempts=0,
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
def history(response: Response):
    records = query("SELECT id,data FROM runs ORDER BY rowid DESC LIMIT 100")
    valid = []
    for uid, raw in records:
        try:
            valid.append(saved_run(uid, raw))
        except ValueError:
            continue
    response.headers["X-History-Skipped"] = str(len(records) - len(valid))
    return valid


def saved_run(uid, raw):
    """Read old reports as written. Never repair or rescore a damaged record."""
    if not isinstance(raw, str):
        raise ValueError("Missing run")
    try:
        data = json.loads(raw)
        json.dumps(data, allow_nan=False).encode("utf8")
    except (RecursionError, OverflowError) as exc:
        raise ValueError("Unreadable run") from exc
    if not (
        isinstance(data, dict)
        and data.get("id") == uid
        and isinstance(data.get("config"), dict)
        and isinstance(data["config"].get("name"), str)
        and isinstance(data["config"].get("levels"), list)
        and isinstance(data.get("summary"), dict)
        and isinstance(data.get("estimated"), (int, float))
        and isinstance(data.get("rows"), list)
        and all(
            isinstance(r, dict) and isinstance(r.get("label"), str)
            for r in data["rows"]
        )
    ):
        raise ValueError("Invalid run envelope")
    return data


@app.get("/api/runs/{uid}")
def get(uid: str):
    with lock:
        purge()
        if uid in jobs:
            return jobs[uid]
    rows = query("SELECT data FROM runs WHERE id=?", (uid,))
    if not rows:
        raise HTTPException(404, "Run missing")
    try:
        return saved_run(uid, rows[0][0])
    except ValueError:
        raise HTTPException(
            422, "Stored run is unreadable. Original preserved."
        ) from None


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
        match_rates(rows[-1], FIXTURE)
    return dict(
        normalizationVersion=VERSION,
        modelRevision=xlit.REVISION,
        evaluationMode="normalized",
        profiles=profiles(rows, c),
        simulation=True,
        id="example",
        config=c.model_dump(),
        rows=rows,
        summary=dict(aggregate(rows), skipped=0),
        boundary=boundary(rows, c.limit),
        requests=0,
        estimated=0,
        state="illustration",
    )


study_lock = Lock()


@app.post("/api/hybrid")
async def assisted_review(req: Request, pair: hybrid_evaluator.RequestPair):
    if not personal(req):
        raise HTTPException(403, "Personal deployment required")
    if (pair.groq or pair.sarvam) and req.headers.get("x-confirm-text") != "share":
        raise HTTPException(403, "Explicit text sharing consent required")
    # Reserve for bounded retries. No USD to INR conversion is configured.
    requests = 2 * (2 * int(pair.sarvam) + int(pair.groq))
    sarvam_cost = (
        0.004 * (len(pair.reference) + len(pair.hypothesis)) if pair.sarvam else 0
    )
    if (CAP is not None and requests > CAP) or (
        BUDGET is not None and (pair.groq or sarvam_cost > BUDGET)
    ):
        raise HTTPException(403, "Cloud review unavailable under deployment limits")
    stop = Event()
    work = asyncio.create_task(asyncio.to_thread(hybrid_evaluator.evaluate, pair, stop))
    try:
        while not work.done():
            await asyncio.wait([work], timeout=0.2)
            if not work.done() and await req.is_disconnected():
                stop.set()
        return await work
    finally:
        stop.set()


@app.post("/api/validation/study")
def validation_study(req: Request, data: study.Study, check: bool = False):
    if not personal(req):
        raise HTTPException(403, "Local study only")
    if check:
        return dict(fingerprint=data.digest())
    if not study_lock.acquire(blocking=False):
        raise HTTPException(409, "A study is running")
    try:
        return study.report(data)
    finally:
        study_lock.release()


@app.post("/api/validation/plan")
def validation_plan(data: validation.Fixtures, speech: bool = False):
    try:
        costs = [sum(synthetic.plan(c).values()) if speech else 0 for c in data.cases]
    except ValueError:
        raise HTTPException(422, "Unsupported synthesis language") from None
    return dict(policy=VERSION, costs=costs, requests=2 * len(costs) if speech else 0)


@app.post("/api/validation/text")
def validation_text(case: validation.Case):
    return validation.evaluate(case)


speech_lock = Lock()


@app.post("/api/validation/speech")
def validation_speech(req: Request, case: validation.Case):
    if not personal(req) or req.headers.get("x-confirm-synthetic") != "paid":
        raise HTTPException(403, "Explicit local confirmation required")
    try:
        limit = sum(synthetic.plan(case).values())
    except ValueError:
        raise HTTPException(422, "Unsupported synthesis language") from None
    run = synthetic.Run(limit, timeout=22)
    if run.limit < limit or (CAP is not None and CAP < 2) or not key():
        raise HTTPException(400, "Check API configuration and limits")
    if not speech_lock.acquire(blocking=False):
        raise HTTPException(409, "Synthetic speech is busy")
    try:
        return run.report([run.one(case)])
    finally:
        speech_lock.release()


dist = Path(__file__).resolve().parents[1] / "frontend/dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True))
