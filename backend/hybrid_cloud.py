"""Bounded text-only transports. Do not log bodies, credentials or exceptions."""

import os
import time
from contextvars import ContextVar
from email.utils import parsedate_to_datetime
from math import ceil
from threading import Lock

import httpx

cancel_event = ContextVar("cancel_event", default=None)


def retry_seconds(value):
    try:
        return max(1, int(value))
    except ValueError:
        try:
            return max(1, ceil(parsedate_to_datetime(value).timestamp() - time.time()))
        except (ValueError, TypeError, OverflowError, OSError):
            return 60


MODEL = "openai/gpt-oss-20b"
ENDPOINTS = {
    "groq": ("https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY", 10.5),
    "sarvam": ("https://api.sarvam.ai/transliterate", "SARVAM_API_KEY", 1.1),
}
_locks = {k: Lock() for k in ENDPOINTS}
_next = dict.fromkeys(ENDPOINTS, 0.0)


def configured(provider):
    return bool(os.getenv(ENDPOINTS[provider][1])) and (
        provider != "groq" or os.getenv("GROQ_MODEL", MODEL) == MODEL
    )


def post(provider, payload, validate):
    url, env, spacing = ENDPOINTS[provider]
    start = time.monotonic()
    meta = dict(provider=provider, status="unavailable", attempts=0, latencyMs=0)
    if not configured(provider):
        return meta
    key = os.environ[env]
    groq = provider == "groq"
    headers = (
        {"Authorization": "Bearer " + key} if groq else {"api-subscription-key": key}
    )
    if groq:
        meta["model"] = MODEL
    if not _locks[provider].acquire(timeout=2):
        return dict(meta, status="busy")
    try:
        for attempt in range(2):
            delay = _next[provider] - time.monotonic()
            if delay > 12:
                meta["status"] = "rate_limited"
                break
            cancel = cancel_event.get()
            if cancel is not None:
                if cancel.wait(max(0, delay)):
                    meta["status"] = "cancelled"
                    break
            elif delay > 0:
                time.sleep(delay)
            _next[provider] = time.monotonic() + spacing
            meta["attempts"] += 1
            if not groq:
                meta["characters"] = len(payload["input"]) * meta["attempts"]
                meta["estimatedINR"] = meta["characters"] * 0.002
            try:
                res = httpx.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=httpx.Timeout(22, connect=6),
                    follow_redirects=False,
                    trust_env=False,
                )
            except httpx.ConnectError:
                meta["status"] = "connection_failed"
                if not attempt:
                    continue
                break
            except (httpx.HTTPError, UnicodeError):
                meta["status"] = "transport_error"
                break
            meta["http"] = res.status_code
            if res.status_code == 429:
                meta["status"] = "rate_limited"
                pause = retry_seconds(res.headers.get("retry-after", "60"))
                _next[provider] = max(_next[provider], time.monotonic() + max(1, pause))
                if not attempt and 0 < pause <= 10:
                    continue
                break
            if res.status_code == 503:
                pause = retry_seconds(res.headers.get("retry-after", "1"))
                _next[provider] = max(_next[provider], time.monotonic() + pause)
                if not attempt and pause <= 10:
                    continue
            if res.status_code != 200:
                meta["status"] = "provider_error"
                break
            try:
                if len(res.content) > 200000 or any(
                    os.getenv(k) and os.environ[k].encode() in res.content
                    for k in ("SARVAM_API_KEY", "GROQ_API_KEY")
                ):
                    raise ValueError
                body = res.json()
                if groq:
                    usage = body["usage"]
                    a, b = usage["prompt_tokens"], usage["completion_tokens"]
                    if any(type(n) is not int or not 0 <= n <= 1000000 for n in (a, b)):
                        raise ValueError
                    meta.update(
                        inputTokens=a,
                        outputTokens=b,
                        estimatedUSD=(a * 0.17 + b * 0.36) / 1e6,
                    )
                meta.update(data=validate(body), status="ok")
            except (
                ValueError,
                KeyError,
                IndexError,
                TypeError,
                AttributeError,
                RecursionError,
            ):
                meta["status"] = "invalid_response"
            break
    finally:
        _locks[provider].release()
        meta["latencyMs"] = round((time.monotonic() - start) * 1000)
    return meta
