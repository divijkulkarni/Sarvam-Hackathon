import json
import math
import os
import random
import time
from contextvars import ContextVar
from pathlib import Path
from typing import Literal, Protocol

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel, Field, model_validator

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
LANG = "unknown hi-IN bn-IN kn-IN ml-IN mr-IN od-IN pa-IN ta-IN te-IN en-IN gu-IN as-IN ur-IN ne-IN kok-IN ks-IN sd-IN sa-IN sat-IN mni-IN brx-IN mai-IN doi-IN".split()
MODES = "transcribe verbatim codemix translit translate".split()
LEVELS = [
    "30 dB",
    "20 dB",
    "15 dB",
    "10 dB",
    "5 dB",
    "0 dB",
    "0.75x",
    "0.90x",
    "1.10x",
    "1.25x",
    "1.50x",
    "Telephone",
    "Quiet",
    "Clipped",
]


def limits():
    try:
        rate = float(os.getenv("RATE_INR", ".49"))
        cap = int(os.environ["MAX_REQUESTS"]) if os.getenv("MAX_REQUESTS") else None
        budget = float(os.environ["MAX_INR"]) if os.getenv("MAX_INR") else None
        timeout = float(os.getenv("TIMEOUT", "45"))
        if (
            not all(math.isfinite(x) and x > 0 for x in [rate, timeout])
            or (budget is not None and not (math.isfinite(budget) and budget > 0))
            or (cap is not None and cap < 1)
        ):
            raise ValueError
        return rate, cap, budget, timeout, True
    except (ValueError, OverflowError):
        return 0, 0, 0, 45, False


RATE, CAP, BUDGET, TIMEOUT, LIMITS_VALID = limits()


def key():
    return os.getenv("SARVAM_API_KEY", "").strip()


class Config(BaseModel, extra="forbid"):
    start: float = Field(0, ge=0, le=30)
    end: float = Field(0, ge=0, le=30)
    annotations: str = Field("", max_length=2000)
    reference: str = Field("", max_length=3000)
    language: str = "unknown"
    mode: str = "transcribe"
    model: Literal["saaras:v4", "saaras:v3"] = "saaras:v4"
    terms: str = Field("", max_length=3200)
    critical: str = Field("", max_length=500)
    fillers: str = Field("", max_length=100)
    digits: bool = True
    punctuation: bool = True
    levels: list[str] = Field(default_factory=list, max_length=len(LEVELS))
    noise: Literal["White", "Pink"] = "Pink"
    seed: int = Field(42, ge=0, le=2147483647)
    limit: float = Field(0.25, ge=0, le=10)
    source: Literal["Sample", "Live"] = "Sample"
    retain: bool = False
    approve: bool = Field(False, strict=True)
    name: str = Field("Untitled", max_length=80)
    accent: str = Field("", max_length=80)

    @model_validator(mode="after")
    def validate_config(self):
        if (
            self.language not in LANG
            or self.mode not in MODES
            or set(self.levels) - set(LEVELS)
        ):
            raise ValueError("Unsupported settings")
        if (
            len(self.keyterms) > 50
            or any(len(t) > 64 for t in self.keyterms)
            or (self.keyterms and self.model != "saaras:v4")
        ):
            raise ValueError("Invalid keyterms")
        self.levels = [x for x in LEVELS if x in self.levels]
        return self

    @property
    def keyterms(self):
        return [t.strip() for t in self.terms.split(",") if t.strip()]


class SpeechProvider(Protocol):
    def transcribe(self, audio: bytes, c: Config) -> tuple[str, str | None]: ...


class ProviderError(Exception):
    pass


stt_attempts: ContextVar[int] = ContextVar("stt_attempts", default=0)


class SarvamProvider:
    def transcribe(self, audio, c, *, retry_connect=True):
        fields = dict(language_code=c.language, mode=c.mode, model=c.model)
        if c.keyterms:
            fields["keyterms"] = json.dumps(c.keyterms)
        for attempt in range(2):
            try:
                stt_attempts.set(stt_attempts.get() + 1)
                r = httpx.post(
                    "https://api.sarvam.ai/speech-to-text",
                    headers={"api-subscription-key": key()},
                    data=fields,
                    files={"file": ("clip.wav", audio, "audio/wav")},
                    timeout=TIMEOUT,
                )
            except httpx.ConnectError:
                if attempt or not retry_connect:
                    raise ProviderError("Connection failed")
                time.sleep(0.5 + random.random())
                continue
            except httpx.HTTPError:
                raise ProviderError(
                    "Network timeout or interruption. Check usage before retrying."
                )
            if r.status_code == 429:
                delay = r.headers.get("Retry-After", "")
                raise ProviderError(
                    "Rate limited. Retry later."
                    + ((" Wait " + delay + " seconds.") if delay.isdecimal() else "")
                )
            if not r.is_success:
                raise ProviderError(
                    {
                        400: "Unsupported input or configuration",
                        401: "Check API key",
                        403: "Access denied",
                        402: "Insufficient credits",
                        422: "Invalid audio or configuration",
                    }.get(r.status_code, "Provider HTTP " + str(r.status_code))
                )
            try:
                obj = r.json()
                if (
                    not isinstance(obj, dict)
                    or not isinstance(obj.get("transcript"), str)
                    or len(obj["transcript"]) > 5000
                ):
                    raise ValueError
                return obj["transcript"], obj.get("language_code") if obj.get(
                    "language_code"
                ) in LANG else None
            except ValueError:
                raise ProviderError("Invalid provider response")


FIXTURE = "Kal morning mujhe Pune se Mumbai ki ticket book karni hai budget fifteen hundred rupees hai aur return ticket cancel mat karna"


def fixture(label):
    return {
        "15 dB": FIXTURE.replace("Pune", "Poona"),
        "10 dB": FIXTURE.replace("fifteen", "fifty").replace("mat ", ""),
        "5 dB": "Kal morning mujhe Mumbai ki ticket book karni hai budget fifty hundred rupees hai aur return ticket cancel karna",
        "0 dB": "morning ticket book karni hai",
    }.get(label, FIXTURE)
