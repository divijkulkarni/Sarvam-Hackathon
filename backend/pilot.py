"""Three-clip pilot. Offline by default. Only explicit, fingerprint-bound approval sends audio."""

import argparse
import io
import json
import wave
from hashlib import sha256
from pathlib import Path
from typing import Literal

from pydantic import Field

from . import provider, study

CATEGORIES = ("prohibition", "decimal-inr", "loanword")


class Clip(study.Record):
    id: study.Token
    category: Literal["prohibition", "decimal-inr", "loanword"]
    reference: study.Label
    reviewer: study.Token
    independentlyReviewed: bool
    consentToSarvam: bool
    sha256: str = Field(pattern="^[a-f0-9]{64}$")


class Plan(study.Record):
    accountRateINR: float = Field(gt=0, allow_inf_nan=False)
    billingVerified: bool
    clips: list[Clip] = Field(min_length=3, max_length=3)


def prepare(path):
    if path.stat().st_size > 50000:
        raise ValueError
    plan = Plan.model_validate_json(path.read_bytes())
    if (
        not plan.billingVerified
        or plan.accountRateINR != 0.49
        or not provider.LIMITS_VALID
        or provider.RATE != plan.accountRateINR
        or (provider.CAP is not None and provider.CAP < 3)
    ):
        raise ValueError
    if {c.category for c in plan.clips} != set(CATEGORIES) or len(
        {c.id.casefold() for c in plan.clips}
    ) != 3:
        raise ValueError
    audio = []
    frames = 0
    for c in plan.clips:
        if not c.independentlyReviewed or not c.consentToSarvam:
            raise ValueError
        f = path.parent / (c.id + ".wav")
        if f.resolve().parent != path.resolve().parent or f.stat().st_size > 400000:
            raise ValueError
        raw = f.read_bytes()
        if sha256(raw).hexdigest() != c.sha256:
            raise ValueError
        with wave.open(io.BytesIO(raw), "rb") as src:
            n = src.getnframes()
            if (src.getnchannels(), src.getsampwidth(), src.getframerate()) != (
                1,
                2,
                16000,
            ) or not 0 < n <= 160000:
                raise ValueError
            pcm = src.readframes(n)
            if len(pcm) != 2 * n:
                raise ValueError
            frames += n
        # Repack only PCM so the upload contains no embedded file metadata.
        buf = io.BytesIO()
        with wave.open(buf, "wb") as dest:
            dest.setparams((1, 2, 16000, n, "NONE", ""))
            dest.writeframes(pcm)
        audio.append(buf.getvalue())
    estimate = frames / 16000 / 60 * plan.accountRateINR
    if (
        len(set(audio)) != 3
        or estimate > 0.25
        or (provider.BUDGET is not None and estimate > provider.BUDGET)
    ):
        raise ValueError
    digest = study.fingerprint(
        dict(
            plan=plan.model_dump(),
            model="saaras:v4",
            mode="transcribe",
            language="hi-IN",
        )
    )
    return (
        plan,
        audio,
        dict(
            fingerprint=digest,
            plannedRequests=3,
            seconds=frames / 16000,
            estimatedINR=estimate,
        ),
    )


def run(path, output, approval=None):
    plan, audio, summary = prepare(path)
    if approval is None:
        return dict(summary, requests=0)
    if approval != summary["fingerprint"] or not provider.key() or output is None:
        raise ValueError
    cfg = provider.Config(
        source="Live",
        language="hi-IN",
        mode="transcribe",
        model="saaras:v4",
        approve=True,
    )
    engine = provider.SarvamProvider()
    with output.open("x", encoding="utf8") as stream:
        for c, content in zip(plan.clips, audio):
            text, lang = engine.transcribe(content, cfg, retry_connect=False)
            stream.write(
                json.dumps(
                    dict(fingerprint=approval, id=c.id, language=lang, hypothesis=text),
                    ensure_ascii=False,
                )
                + "\n"
            )
            stream.flush()
    return dict(summary, requests=3)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("manifest", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--confirm-paid")
    args = p.parse_args()
    try:
        result = run(args.manifest, args.output, args.confirm_paid)
    except Exception:
        p.error(
            "Stopped. Check consent, references, WAV files, hashes, billing and usage before any further attempt."
        )
    print(json.dumps(result))


if __name__ == "__main__":
    main()
