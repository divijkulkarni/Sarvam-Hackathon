"""Advisory classifications for a paired development experiment only."""

from .hybrid_evaluator import fold

ACCEPT = "accept"
REJECT = "reject"
WAIT = "abstain"


def result(decision, flags=(), missing=False, reason=""):
    return dict(
        decision=decision, flags=sorted(set(flags)), unscored=missing, reason=reason
    )


def warning(kind):
    return {
        "time": "temporal",
        "date": "temporal",
        "unit": "quantity",
        "name": "entity",
        "negation scope": "negation",
        "amount": "currency",
        "unexpected amount": "currency",
        "sign": "number",
        "command or scope": "negation",
    }.get(kind, kind)


def classify(a, b, archived, local, sides, advice):
    # This function receives no dataset labels, row IDs or partition information.
    f = local["fields"]
    flags = f["flags"]
    x, y = f["reference"], f["hypothesis"]
    old = archived["decision"]
    A = result(old, archived["flags"], archived["errors"] is None, "selective-1")
    projections = [
        (i, r["data"]["text"]) for i, r in enumerate(sides) if r.get("status") == "ok"
    ]
    exact = any(fold(t) == fold((b, a)[i]) for i, t in projections)
    B = result(
        ACCEPT if exact else WAIT,
        missing=not projections,
        reason="exact projection" if exact else "no exact projection",
    )
    valid = advice.get("status") == "ok"
    review = advice.get("data", {})
    C = result(
        {"equivalent": ACCEPT, "different": REJECT}.get(review.get("decision"), WAIT),
        review.get("critical_changes", ()),
        not valid,
        review.get("relationship", advice["status"]),
    )
    uncertain = bool(x["uncertain"] or y["uncertain"])
    strong = (
        f["identifierStatus"] == "mismatch"
        or "negation" in flags
        or "negation scope" in flags
        or any(k in flags and x[k] and y[k] for k in ("time", "date", "temporal"))
        or bool(
            set(flags) & {"number", "currency", "quantity", "sign"}
            and x["amounts"]
            and y["amounts"]
        )
    )
    if f["canonicalEquivalent"]:
        decision, why = ACCEPT, "canonical"
    elif flags:
        decision, why = (
            (REJECT, "structured conflict")
            if strong
            and not uncertain
            and f["identifierStatus"] != "separator difference"
            else (WAIT, "field review")
        )
    elif f["punctuationCandidate"]:
        decision, why = ACCEPT, "terminal punctuation"
    elif (
        uncertain
        or f["orthographicCandidates"]
        or f["precisionChanged"]
        or archived["flags"]
    ):
        decision, why = WAIT, "needs context"
    else:
        decision, why = old, "retained V9"
    L = result(decision, flags, decision == WAIT and A["unscored"], why)
    isolated = local["mismatch"] and min(len(a.split()), len(b.split())) == 1
    if flags or f["canonicalEquivalent"]:
        D = L.copy()
    elif isolated:
        D = result(WAIT, reason="isolated cross-script")
    elif C["decision"] == REJECT and (exact or decision == ACCEPT):
        D = result(WAIT, reason="disagreement")
    elif review.get("critical_changes"):
        D = result(WAIT, reason="contextual warning")
    elif (
        decision == WAIT
        and why == "retained V9"
        and exact
        and C["decision"] == ACCEPT
        and local["ready"]
        and not local["differences"]
    ):
        D = result(ACCEPT, reason="whole projection with context")
    else:
        D = L.copy()
    D["flags"] = sorted(set(flags + C["flags"]))
    return dict(A=A, B=B, C=C, D=D, L=L)
