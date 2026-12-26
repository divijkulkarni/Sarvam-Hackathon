"""Synthetic development pairs only. Never read user runs or reserved data."""

import argparse
import json
from pathlib import Path

from . import groq_reviewer, sarvam_transliteration

# Expected lexical relation is for reporting only. Ambiguous pairs are not positives.
CASES = [
    ("drive", "hi", "gadi reverse karo", "गाड़ी रिवर्स करो", "same"),
    ("water", "hi", "two rivers meet here", "टू रिवर्स मीट हियर", "same"),
    ("isolated", "hi", "reverse", "रिवर्स", "ambiguous"),
    ("isolated2", "hi", "rivers", "रिवर्स", "ambiguous"),
    (
        "medical",
        "hi",
        "Monday ko cholesterol test aur ultrasound hai",
        "मंडे को कोलेस्ट्रॉल टेस्ट और अल्ट्रासाउंड है",
        "same",
    ),
    ("decimal", "hi", "five hundred point zero five rupees", "₹500.05", "same"),
    ("amount", "hi", "five hundred point five zero rupees", "₹500.05", "different"),
    ("weekday", "hi", "Monday ko test hai", "संडे को टेस्ट है", "different"),
    ("negation", "hi", "payment nahee karo", "पेमेंट करो", "different"),
    ("grammar", "hi", "rahne do", "रहने दो", "same"),
    ("vowel", "hi", "दिन", "दीन", "different"),
    ("aspiration", "hi", "कल", "खल", "different"),
    ("nasal", "hi", "है", "हैं", "different"),
    ("nukta", "hi", "फ़ाइल", "फाइल", "same"),
    ("marathi", "mr", "udya meeting aahe", "उद्या meeting आहे", "same"),
    ("retroflex", "mr", "काल", "काळ", "different"),
    ("time", "mr", "9 AM la ya", "९ PM ला या", "different"),
    ("dose", "mr", "point five milligrams", "५ mg", "different"),
    ("name", "mr", "Dr Meera la call kara", "डॉ मीरा ला कॉल करा", "same"),
    ("merge", "mr", "mala e mail pathva", "मला ईमेल पाठवा", "same"),
    ("code", "mr", "OTP Ab012", "OTP AB012", "different"),
    ("translation", "mr", "tomorrow", "उद्या", "different"),
]

ROOT = Path("reports/hybrid_v9")
LOG = ROOT / "synthetic.jsonl"


def collect():
    cache = {}
    ROOT.mkdir(exist_ok=True, parents=True)
    seen = (
        {json.loads(line)["id"] for line in LOG.read_text(encoding="utf8").splitlines()}
        if LOG.exists()
        else set()
    )
    for name, lang, a, b, _ in CASES:
        if name in seen:
            continue
        language = lang + "-IN"
        sides = [sarvam_transliteration.convert(x, language, cache) for x in (a, b)]
        advice = groq_reviewer.review(a, b, language)
        with LOG.open("a", encoding="utf8") as f:
            f.write(
                json.dumps(
                    dict(
                        id=name,
                        reference=a,
                        hypothesis=b,
                        language=language,
                        sides=sides,
                        advice=advice,
                    ),
                    ensure_ascii=False,
                )
                + "\n"
            )
        print(name, [x["status"] for x in sides], advice["status"], flush=True)


def summarize():
    from collections import Counter
    from statistics import median

    from .hybrid_evaluator import combine, local
    from .hybrid_fields import compare

    if not LOG.exists():
        raise SystemExit(
            "No synthetic log. Use --live only for authorized synthetic collection."
        )
    records = {
        r["id"]: r for r in map(json.loads, LOG.read_text(encoding="utf8").splitlines())
    }
    results = []
    by_mode = {}
    calls = []
    for name, lang, a, b, label in CASES:
        r = records[name]
        assert (a, b, lang + "-IN") == (r["reference"], r["hypothesis"], r["language"])
        sides, advice = r["sides"], r["advice"]
        calls.extend([*sides, advice])
        base = local(a, b, r["language"])
        d = base["v9"]["diagnostic"] or {}
        modes = {}
        for mode, s, g in [
            ("local", None, None),
            ("sarvam", sides, None),
            ("groq", None, advice),
            ("both", sides, advice),
        ]:
            modes[mode] = combine(base, s, g)
            by_mode.setdefault(mode, Counter())[
                label + " / " + modes[mode]["status"]
            ] += 1
        results.append(
            dict(
                id=name,
                label=label,
                strict=base["strict"],
                normalized=base["normalized"],
                v9=d.get("score"),
                v9Diagnostic=d or None,
                ready=d.get("modelReady"),
                v9Risks=base["v9"]["risks"],
                protected=base["protected"],
                modes=modes,
            )
        )

    def cost(calls):
        stats = {}
        for p in ("sarvam", "groq"):
            group = [x for x in calls if x.get("provider") == p and x["attempts"]]
            if not group:
                continue
            stats[p] = dict(
                status=Counter(x["status"] for x in group),
                medianElapsedMs=median(x["latencyMs"] for x in group),
                **{
                    k: sum(x.get(k, 0) for x in group)
                    for k in (
                        "attempts",
                        "characters",
                        "inputTokens",
                        "outputTokens",
                        "estimatedINR",
                        "estimatedUSD",
                    )
                },
            )
        return stats

    info = dict(
        n=len(results),
        modes=by_mode,
        usage=cost(calls),
        modelReady=sum(r["ready"] is True for r in results),
        scoredV9=sum(r["v9"] is not None for r in results),
        zeroV9=sum(bool(r["v9"] and r["v9"]["errors"] == 0) for r in results),
    )
    probes = ROOT / "probes.jsonl"
    if probes.exists():
        info["probeUsage"] = cost(
            [
                json.loads(line)[1]
                for line in probes.read_text(encoding="utf8").splitlines()
            ]
        )
    for split in ("development", "regression"):
        rows = (
            Path("datasets/vcrd_v1/splits", split + ".jsonl")
            .read_text(encoding="utf8")
            .splitlines()
        )
        counts = {}
        for row in map(json.loads, rows):
            check = compare(
                row["reference"], row["hypothesis"], row["language"] + "-IN"
            )
            for key in row["expected_critical_changes"] or [row["relationship"]]:
                count = counts.setdefault(key, Counter())
                count["n"] += 1
                count["specificFlag"] += key in check["flags"]
                count["anyFlag"] += bool(check["flags"])
                count["orthography"] += bool(check["orthographicCandidates"])
        info[split] = counts
    for f, value in [("summary", info), ("cases", results)]:
        (ROOT / (f + ".json")).write_text(
            json.dumps(value, indent=2, ensure_ascii=False), encoding="utf8"
        )
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    if parser.parse_args().live:
        from dotenv import load_dotenv

        load_dotenv(".env", interpolate=False)
        collect()
    summarize()
