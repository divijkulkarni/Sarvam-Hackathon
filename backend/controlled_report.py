"""Summarize frozen inputs, archived decisions and independent provider checkpoints."""

import csv
import json
from collections import Counter
from itertools import combinations
from statistics import median
from time import perf_counter

from .controlled_rules import classify, warning

MODES = "ABCDL"


def ratio(n, d):
    return n / d if d else None


def stats(seq, mode):
    eligible = [r for r in seq if r["target"] != "review"]
    p = [r for r in eligible if r["target"] != "negative"]
    n = [r for r in eligible if r["target"] == "negative"]

    def count(rows, decision):
        return sum(r[mode]["decision"] == decision for r in rows)

    tp, fp, tn, fn = (
        count(p, "accept"),
        count(n, "accept"),
        count(n, "reject"),
        count(p, "reject"),
    )
    decisions = tp + fp + tn + fn
    crit = [r for r in eligible if r["source"].startswith("V")]
    correct = extra = missed = 0
    for r in crit:
        actual = {warning(f) for f in r[mode]["flags"]}
        expected = set(r["critical"])
        correct += len(actual & expected)
        extra += len(actual - expected)
        missed += len(expected - actual)
    warns = sum(bool(r[mode]["flags"]) for r in crit)
    detected = sum(bool(r["critical"] and r[mode]["flags"]) for r in crit)
    expected = sum(bool(r["critical"]) for r in crit)
    measures = mode != "B"
    return dict(
        mode=mode,
        total=len(seq),
        eligible=len(eligible),
        positives=len(p),
        negatives=len(n),
        correctAccept=tp,
        falseAccept=fp,
        correctReject=tn,
        falseReject=fn,
        abstain=len(eligible) - decisions,
        unscored=sum(r[mode]["unscored"] for r in eligible),
        allUnscored=sum(r[mode]["unscored"] for r in seq),
        allAbstain=count(seq, "abstain"),
        reviewOnlyDecided=sum(
            r["target"] == "review" and r[mode]["decision"] != "abstain" for r in seq
        ),
        coverage=ratio(decisions, len(eligible)),
        selectiveAccuracy=ratio(tp + tn, decisions),
        acceptPrecision=ratio(tp, tp + fp),
        acceptRecall=ratio(tp, len(p)),
        falseAcceptRate=ratio(fp, len(n)),
        falseRejectRate=ratio(fn, len(p)),
        criticalEligible=len(crit),
        expectedWarnings=expected,
        flagged=warns if measures else None,
        detected=detected if measures else None,
        warningPrecision=ratio(detected, warns) if measures else None,
        warningRecall=ratio(detected, expected) if measures else None,
        exactWarningTP=correct if measures else None,
        exactWarningFP=extra if measures else None,
        exactWarningFN=missed if measures else None,
        exactWarningPrecision=ratio(correct, correct + extra) if measures else None,
        exactWarningRecall=ratio(correct, correct + missed) if measures else None,
        criticalAccepted=sum(
            bool(r["critical"]) and r[mode]["decision"] == "accept" for r in crit
        ),
    )


def tables(allrows):
    groups = {
        "overall": allrows,
        "completeEvidence": [r for r in allrows if r["complete"]],
        "loanwords": [r for r in allrows if r["category"] == "loanwords"],
        "codeMixedSentences": [
            r for r in allrows if r["unit"] == "sentence" and r["mixed"]
        ],
    }
    for key in ("lang", "target", "source", "category", "unit"):
        for val in sorted({r[key] for r in allrows}):
            groups[key + "=" + val] = [r for r in allrows if r[key] == val]
    for lang in ("hi", "mr"):
        for unit in ("word", "sentence"):
            groups[lang + "-" + unit] = [
                r for r in allrows if r["lang"] == lang and r["unit"] == unit
            ]
    for field in sorted({f for r in allrows for f in r["critical"]}):
        groups["critical=" + field] = [r for r in allrows if field in r["critical"]]
    return [
        dict(group=key, **stats(seq, m)) for key, seq in groups.items() for m in MODES
    ]


def usage(records):
    seq = sorted(records, key=lambda r: r["start"])
    if not seq:
        return None
    result = {
        k: sum(r.get(k, 0) for r in seq)
        for k in (
            "attempts",
            "inputTokens",
            "outputTokens",
            "estimatedINR",
            "estimatedUSD",
            "characters",
            "latencyMs",
        )
    }
    result.update(
        n=len(seq),
        firstMs=seq[0]["latencyMs"],
        warmMedianMs=median(r["latencyMs"] for r in seq[1:]) if len(seq) > 1 else None,
        wallSeconds=max(r["end"] for r in seq) - seq[0]["start"],
        failureRate=sum(r["status"] != "ok" for r in seq) / len(seq),
        status=Counter(r["status"] for r in seq),
        http=Counter(str(r.get("http")) for r in seq),
    )
    return result


def write_csv(path, data):
    with path.open("w", encoding="utf8", newline="") as f:
        if data:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)


def report(root, rows):
    def load(folder):
        return [
            json.loads(path.read_bytes())
            for path in sorted(folder.glob("*.json"))
            if path.name != "config.json"
        ]

    from .controlled import SELECTION, digest
    from .controlled_cloud import revision

    folder = root / revision()[:16]
    config = json.loads((folder / "config.json").read_bytes())
    if config["version"] != revision() or config["selection"] != digest(
        SELECTION.read_bytes()
    ):
        raise ValueError("Stale checkpoints")
    logs = load(folder)
    pilots = load(root / "pilot")
    main = [j for j in logs if j["kind"] in ("ref", "hyp", "groq")]
    local = {
        r["id"]: r
        for r in map(json.loads, (root / "local.jsonl").read_text("utf8").splitlines())
    }
    if len(local) != len(rows):
        raise SystemExit("Wait for local replay")
    lookup = {}
    for record in main:
        for i, key in enumerate(record["ids"]):
            idx = (key, record["kind"])
            if idx in lookup:
                raise ValueError("Duplicate result")
            lookup[idx] = (
                record["data"][i]
                if record["status"] == "ok"
                else dict(status=record["status"])
            )
    results = []
    failures = []
    conflicts = []
    errors = []
    start = perf_counter()
    for row in rows:
        key = row["id"]
        ref, hyp, groq = [
            lookup.get((key, k), dict(status="not_run")) for k in ("ref", "hyp", "groq")
        ]
        loc = local[key]
        archived = {k: row[k] for k in ("decision", "flags", "errors")}
        modes = classify(row["ref"], row["hyp"], archived, loc, [ref, hyp], groq)
        sources = {
            k: v["status"] for k, v in zip(("ref", "hyp", "groq"), (ref, hyp, groq))
        }
        results.append(
            dict(
                **{
                    k: row[k]
                    for k in (
                        "id",
                        "lang",
                        "unit",
                        "source",
                        "critical",
                        "category",
                        "mixed",
                        "target",
                    )
                },
                complete=all(t == "ok" for t in sources.values()),
                providers=sources,
                **modes,
            )
        )
        if any(t != "ok" for t in sources.values()):
            failures.append(dict(id=key, **sources))
        if modes["B"]["decision"] == "accept" and modes["C"]["decision"] == "reject":
            conflicts.append(
                dict(
                    id=key,
                    lang=row["lang"],
                    target=row["target"],
                    groq=modes["C"]["reason"],
                    hybrid=modes["D"]["decision"],
                )
            )
        for m, r in modes.items():
            if row["target"] != "review" and (
                (r["decision"] == "accept" and row["target"] == "negative")
                or (r["decision"] == "reject" and row["target"] != "negative")
            ):
                errors.append(
                    dict(
                        id=key,
                        mode=m,
                        decision=r["decision"],
                        reason=r["reason"],
                        target=row["target"],
                        critical=",".join(row["critical"]),
                    )
                )
    summary = dict(
        selection=config["selection"],
        aggregationMs=(perf_counter() - start) * 1000,
        complete=len(main) == config["requests"],
        requests=len(main),
        providerMissing=Counter(
            k + ":" + s for r in results for k, s in r["providers"].items() if s != "ok"
        ),
        disagreements=len(conflicts),
        localMs=sum(r["ms"] for r in local.values()),
        modelMs=sum(r["xlitMs"] for r in local.values()),
        otherLocalMs=sum(r["otherMs"] for r in local.values()),
        archivedMs=sum(r["ms"] for r in rows),
        v9ScoreDifferences=sum(
            r["experimental"] != local[r["id"]]["experimental"] for r in rows
        ),
    )
    model_times = [r["xlitMs"] for r in local.values() if r["xlitMs"] > 0]
    summary.update(
        firstModelMs=model_times[0] if model_times else None,
        warmMedianModelMs=median(model_times[1:]) if len(model_times) > 1 else None,
        modelRows=len(model_times),
    )
    summary["providerWallSeconds"] = (
        max(j["end"] for j in main) - min(j["start"] for j in main) if main else None
    )
    for name, batch in [
        ("primary", main),
        ("pilot", pilots),
        ("repeats", [j for j in logs if j not in main]),
    ]:
        summary[name] = {
            p: usage([j for j in batch if j["provider"] == p])
            for p in ("groq", "sarvam")
        }
    repeats = sorted(
        [j for j in pilots + logs if j["kind"] in ("groq2", "groq3", "groq4")],
        key=lambda j: j["kind"],
    )
    stability = []
    for i in range(10):
        labels = [
            j["data"][i].get("data", {}).get("decision")
            if j["status"] == "ok"
            else None
            for j in repeats
        ]
        stability.append(
            dict(
                index=i,
                decisions=labels,
                stable=len(set(labels)) == 1
                if len(labels) == 3 and all(labels)
                else None,
            )
        )
    summary["stability"] = stability
    paired = {
        a + b: Counter(
            r[a]["decision"] + " -> " + r[b]["decision"]
            for r in results
            if r["target"] != "review"
        )
        for a, b in combinations(MODES, 2)
    }
    output = root / (
        "final"
        if summary["complete"] and len(repeats) == 3
        else "partial-" + str(len(logs))
    )
    if output.exists():
        import time

        output = root / ("replay-" + str(time.time_ns()))
    output.mkdir(exist_ok=False)
    for name, data in [("summary", summary), ("paired", paired)]:
        (output / (name + ".json")).write_text(
            json.dumps(data, indent=2), encoding="utf8"
        )
    for m in MODES:
        with (output / (m + ".jsonl")).open("w", encoding="utf8") as stream:
            for r in results:
                stream.write(json.dumps(dict(id=r["id"], **r[m])) + "\n")
    for name, data in [
        ("statistics", tables(results)),
        ("failures", failures),
        ("disagreements", conflicts),
        ("errors", errors),
    ]:
        write_csv(output / (name + ".csv"), data)
    print(output)
