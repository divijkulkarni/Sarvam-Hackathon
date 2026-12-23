import unicodedata as u
from collections import Counter
from math import ceil, isfinite
from statistics import mean, median

import regex as re
from rapidfuzz.distance import Levenshtein as lev


def normalize(s, digits=True, punctuation=True, fillers=""):
    s = u.normalize("NFC", s).casefold()
    if digits:
        s = "".join(str(u.decimal(c)) if c.isdecimal() else c for c in s)
    if punctuation:
        s = re.sub(r"(?<!\d)\p{P}|\p{P}(?!\d)", " ", s)
    return " ".join(w for w in s.split() if w not in fillers.casefold().split())


def score(a, b):
    x, y = a.split(), b.split()
    if not x:
        return None
    alignment = []
    for tag, i, j, k, stop_index in lev.opcodes(x, y):
        for t in range(max(j - i, stop_index - k)):
            alignment.append(
                [
                    tag,
                    x[i + t] if i + t < j else "",
                    y[k + t] if k + t < stop_index else "",
                ]
            )
    c = Counter(t[0] for t in alignment)
    errors = len(alignment) - c["equal"]

    def g(s):
        return re.findall(r"\X", s)

    return dict(
        wer=errors / len(x),
        percent=100 * errors / len(x),
        cer=lev.distance(a, b) / len(a),
        ger=lev.distance(g(a), g(b)) / len(g(a)),
        words=len(x),
        output=len(y),
        errors=errors,
        correct=c["equal"],
        insert=c["insert"],
        delete=c["delete"],
        replace=c["replace"],
        alignment=alignment,
        exact=a == b,
        precision=c["equal"] / len(y) if y else 0,
        recall=c["equal"] / len(x),
        f1=2 * c["equal"] / (len(x) + len(y)),
    )


def risks(a, b, terms):
    # Preserve signed numbers for critical-field review.
    def protected(text):
        return normalize(re.sub(r"(?<!\w)[−-](?=\d)", "−", text))

    a, b = protected(a), protected(b)
    checks = {normalize(w): "marked phrase" for w in terms.split(",") if w.strip()}
    for w in a.split() + b.split():
        if (
            w
            in "am pm kg g kg/l ml km cm mg january february march april may june july august september october november december rupees dollars".split()
            and any(ch.isdecimal() for ch in a + b)
        ):
            checks[w] = "time, date or unit"
        if (
            w
            in "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand lakh crore".split()
        ):
            checks[w] = "spoken quantity"
        if any(c.isdigit() for c in w):
            checks[w] = "number"
        if w in "no never not मत नहीं नका नाही mat nahin cancel".split():
            checks[w] = "command / negation"

    def count(s, w):
        return len(re.findall(r"(?<!\S)" + re.escape(w) + r"(?!\S)", s)) if w else 0

    return [
        dict(term=w, kind=k, expected=count(a, w), heard=count(b, w))
        for w, k in checks.items()
        if count(a, w) != count(b, w)
    ]


def aggregate(rows):
    ok = [r for r in rows if "latency" in r]
    times = sorted(r["latency"] for r in ok if r["latency"] is not None)
    scores = [r["normalized"] for r in ok if r.get("normalized")]
    return dict(
        success=len(ok),
        failed=sum("error" in r for r in rows),
        unscored=len(ok) - len(scores),
        micro=sum(s["errors"] for s in scores) / sum(s["words"] for s in scores)
        if scores
        else None,
        macro=mean(s["wer"] for s in scores) if scores else None,
        ser=mean(not s["exact"] for s in scores) if scores else None,
        median=median(times) if times else None,
        p95=times[ceil(0.95 * len(times)) - 1] if times else None,
        average=mean(times) if times else None,
    )


def boundary(rows, limit):
    last = first = None
    missing = []
    recovery = []
    for r in rows:
        label = r["label"]
        if label != "Clean" and "dB" not in label:
            continue
        if not r.get("normalized"):
            missing.append(label)
        elif r["normalized"]["wer"] > limit:
            first = first or label
        elif first:
            recovery.append(label)
        else:
            last = label
    result = dict(last=last, first=first)
    if missing:
        result["missing"] = missing
    if recovery:
        result["recovery"] = recovery
    return result


def relative(old, new):
    return None if not old or new is None else (new - old) / old


def rtf(t, d):
    if (
        not all(isinstance(x, (float, int)) and isfinite(x) for x in (t, d))
        or d <= 0
        or t < 0
    ):
        return None
    value = t / d
    return value if isfinite(value) else None


def cost(seconds, rate):
    return seconds * rate / 60


def regression(old, new):
    return None if old is None or new is None else 100 * new - 100 * old


def spans(result, annotations):
    if not result or not annotations.strip():
        return None
    tags = annotations.split()
    if len(tags) != result["words"]:
        return {"warning": "Use one tag per normalized word"}
    keeps = Counter()
    totals = Counter()
    boundaries = missed = 0
    last = None
    for tag, (op, a, b) in zip(tags, (r for r in result["alignment"] if r[1])):
        totals[tag] += 1
        keeps[tag] += int(op == "equal")
        if last and last[0] != tag:
            boundaries += 1
            missed += int(last[1] != "equal" or op != "equal")
        last = tag, op
    return dict(
        groups={k: [keeps[k], v] for k, v in totals.items()},
        switches=boundaries,
        affected=missed,
    )
