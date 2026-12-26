"""Text-only development experiment. Offline by default. Never read reserved rows."""

import argparse
import hashlib
import json
import random
from pathlib import Path

import regex as re

ROOT = Path("reports/hybrid_evaluation")
BASE = Path("reports/v9_dataset_baseline/batches")
SEED = 952041
SELECTION = ROOT / "selection.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(p, value):
    with p.open("x", encoding="utf8") as f:
        json.dump(value, f, ensure_ascii=False, indent=1)


def sample():
    dev = {
        r["id"]: r
        for r in map(
            json.loads,
            Path("datasets/vcrd_v1/splits/development.jsonl")
            .read_text("utf8")
            .splitlines(),
        )
    }
    rng = random.Random(SEED)
    out = []
    used = set()
    for lang in ("hi", "mr"):
        for group in ("W." + lang + ".dev", "S." + lang + ".dev", "V.both.development"):
            pool = {}
            for path in sorted(BASE.glob(group + ".*.jsonl")):
                for row in map(json.loads, path.read_text("utf8").splitlines()):
                    if row["lang"] != lang:
                        continue
                    a, b = row["ref"], row["hyp"]
                    if not all(
                        t.strip()
                        and len(t) <= 450
                        and not re.search(r"[\r\n|@]|https?://|\d{8}", t)
                        for t in (a, b)
                    ):
                        continue
                    v = dev[row["id"]] if group.startswith("V") else {}
                    if v:
                        assert (
                            v["source"] == "synthetic"
                            and v["partition"] == "development"
                            and (a, b) == (v["reference"], v["hypothesis"])
                        )
                    key = row["category"]
                    if key == "negative_pairs":
                        key = (v["expected_critical_changes"] or ["other"])[0]
                    row.update(
                        source=group,
                        critical=v.get("expected_critical_changes", []),
                        mixed=v.get("code_switched", False),
                        unit="word"
                        if max(len(a.split()), len(b.split())) == 1
                        else "sentence",
                    )
                    row.pop("pairs", None)
                    pool.setdefault(key, []).append(row)
            quotas = (
                {"word": 100}
                if group.startswith("W")
                else {"sentence": 100}
                if group.startswith("S")
                else {
                    ("hindi" if lang == "hi" else "marathi") + "_vocabulary": 40,
                    ("hindi" if lang == "hi" else "marathi") + "_sentences": 40,
                    ("hinglish" if lang == "hi" else "marathi_english"): 40,
                    "loanwords": 40,
                    "numbers_currency_temporal": 40,
                    "ambiguous_pairs": 20,
                    "number": 12,
                    "currency": 6,
                    "quantity": 10,
                    "entity": 10,
                    "temporal": 12,
                    "identifier": 10,
                    "negation": 12,
                    "other": 8,
                }
            )
            for key, n in quotas.items():
                candidates = pool[key]
                rng.shuffle(candidates)
                candidates.sort(key=lambda r: r["target"] != "orthographic")
                for r in candidates:
                    pair = (r["ref"].strip().casefold(), r["hyp"].strip().casefold())
                    if pair in used:
                        continue
                    used.add(pair)
                    out.append(r)
                    n -= 1
                    if n == 0:
                        break
                if n:
                    raise RuntimeError((lang, key, n))
    rng.shuffle(out)
    assert len(out) == len(used) == len({r["id"] for r in out}) == 1000
    return out


def execute(args):
    from . import controlled_cloud as c

    if (
        digest(SELECTION.read_bytes())
        != "349fd2420132ef777717059d65cf73745ee837e46b05c460f30d344864c02cf9"
    ):
        raise SystemExit("Unexpected sample")
    rows = json.loads(SELECTION.read_bytes())
    jobs = list(c.jobs(rows))
    print(len(jobs), sum(len(x[2][1]) for x in jobs if x[0] != "groq"), flush=True)
    if args.action == "local":
        from .controlled_local import measure

        measure(ROOT, rows)
    elif args.action == "report":
        from .controlled_report import report

        report(ROOT, rows)
    elif args.action == "pilot" and args.live:
        c.enable()
        c.pilot(ROOT)
    elif args.action == "run" and args.live:
        c.enable()
        c.collect(ROOT, jobs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["freeze", "pilot", "run", "report", "local"])
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    ROOT.mkdir(exist_ok=True, parents=True)
    if args.action == "freeze":
        rows = sample()
        save(SELECTION, rows)
        print(
            digest(SELECTION.read_bytes()),
            len(rows),
            sum(len(r[k]) for r in rows for k in ("ref", "hyp")),
        )
        return
    execute(args)


if __name__ == "__main__":
    main()
