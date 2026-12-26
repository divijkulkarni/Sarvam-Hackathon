"""Local, bounded comparison rules. Never feed canonical text to a provider."""

import unicodedata
from collections import Counter

import regex as re

from . import xlit
from .routing import UNITS, compare, incompatible, script
from .routing import VERSION as VERSION


def groups(spec):
    return {word: key for key, words in spec.items() for word in words.split()}


VALUES = groups(
    {
        0: "zero शून्य",
        1: "one एक ek",
        2: "two दो दोन do",
        3: "three तीन teen",
        4: "four चार chaar",
        5: "five पाँच पाच paanch panch",
        6: "six छह सहा",
        7: "seven सात",
        8: "eight आठ",
        9: "nine नौ नऊ",
        10: "ten दस दहा",
        11: "eleven ग्यारह अकरा",
        12: "twelve बारह बारा",
        13: "thirteen तेरह तेरा",
        14: "fourteen चौदह चौदा",
        15: "fifteen पंद्रह पंधरा pandrah",
        16: "sixteen सोलह सोळा",
        17: "seventeen सत्रह सतरा",
        18: "eighteen अठारह अठरा",
        19: "nineteen उन्नीस एकोणीस",
        20: "twenty बीस वीस",
        30: "thirty तीस",
        40: "forty चालीस चाळीस",
        50: "fifty पचास पन्नास",
        60: "sixty साठ",
        70: "seventy सत्तर",
        80: "eighty अस्सी ऐंशी",
        90: "ninety नब्बे नव्वद",
        500: "पाचशे",
        1500: "पंधराशे",
    }
)
SCALE = groups(
    {
        100: "hundred सौ शंभर sau",
        1000: "thousand हजार hazaar hazar",
        100000: "lakh लाख",
        10000000: "crore करोड़ कोटी karod",
    }
)
CURRENCY = groups(
    {
        "inr": "₹ inr rs rupee rupees रुपये रुपए रूपये रुपया रूपया रूपए रुपयें रूपयें rupaye रुपीस रूपीस रुपीज़ रूपीज़ रुपीज रूपीज रुपी रूपी",
        "usd": "$ usd dollar dollars",
        "eur": "€ euro euros",
        "gbp": "£ gbp pounds",
    }
)
VARIANTS = {"हज़ार": "हजार", "पांच": "पाँच", "पन्द्रह": "पंद्रह", "नही": "नहीं", "कैंसिल": "कैंसल"}
NEG = set(
    "not no never don't cannot can't without नहीं मत ना न नाही नको नका नये nahi nahin mat na nako naka".split()
)
COMMANDS = groups(
    {
        "cancel": "cancel कैंसल कैंसिल कॅन्सल कैन्सल रद्द radd",
        "book": "book बुक बूक",
        "pay": "pay पे भुगतान भरा भरें भरणे चुकाना चुकाओ चुकाएं bhugtan bhara",
        "transfer": "transfer ट्रांसफर ट्रान्सफर ट्रांसफ़र ट्रान्स्फर",
        "delete": "delete डिलीट डिलिट हटाओ हटाना हटाएं हटा काढा काढ मिटाओ मिटाएं hatao hatana kadha mitao",
        "send": "send सेंड भेजना भेजो भेज भेजें भेजिए पाठवा पाठव पाठवणे bhejna bhejo bhej bhejiye pathva pathava pathav",
        "stop": "stop स्टॉप रोको रोकना रोक रोकें थांबा थांब थांबवा roko rokna thamba thamb",
        "allow": "allow अलाउ अलाऊ अनुमति परवानगी मंजूर मंजूरी anumati parvangi",
        "deny": "deny डिनाय डीनाय मना मनाई नकार नामंजूर mana nakar",
        "reschedule": "reschedule रीस्केड्यूल रीशेड्यूल रिस्केड्यूल रिशेड्यूल",
    }
)
TOKEN = re.compile(
    # Keep shorthand decimals opaque so punctuation removal cannot inflate a dose.
    r"(?<!\brs)[+-]?\.\d+[\p{L}\p{M}]*|"
    r"[+\-−]?\d+(?:[.,:/\-]\d+)*[\p{L}\p{M}]*|[\p{L}\p{M}\d]+(?:'[\p{L}]+)?|\p{Sc}|[^\s]"
)
DIGIT = re.compile(
    r"[+-]?(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d+)?"
)
AMBIG = {"do", "teen", "तेरा"}


NUMBER_WORDS = set(VALUES) | set(SCALE)


def parse(words):
    """Descending scales with at most one small coefficient per scale."""
    total = part = 0
    prev = 10**9
    hundred = False
    for word in words:
        if word in SCALE:
            scale = SCALE[word]
            if scale == 100:
                if hundred or not 0 < part < 100:
                    return None
                part *= 100
                hundred = True
            else:
                if scale >= prev or not 0 < part < 1000:
                    return None
                total += part * scale
                part = 0
                hundred = False
                prev = scale
        else:
            v = VALUES[word]
            if v == 0 and len(words) > 1:
                return None
            if part % 100 and not (
                part % 100 >= 20 and part % 10 == 0 and 0 < v < 10 and word.isascii()
            ):
                return None
            if part and v >= 100:
                return None
            part += v
            if part >= 100:
                hundred = True
    return str(total + part)


def currency_tokens(raw):
    # Ignore invisible separators only inside a recognized currency marker.
    def clean(match):
        word = match[0]
        joined = re.sub(r"[\u200b-\u200d\ufeff]", "", word)
        return joined if joined in CURRENCY else word

    if re.search(r"[\u200b-\u200d\ufeff]", raw):
        raw = re.sub(r"[\p{L}\p{M}\u200b-\u200d\ufeff]+", clean, raw)
    # Preserve an explicit leading minus on the amount, including after folding digits.
    raw = re.sub(r"(?<![\w.])-\s*([₹$€£])\s*(?=\d)", r"\1-", raw)
    return [VARIANTS.get(w, w) for w in TOKEN.findall(raw)], raw


def canonical(text, trace=None):
    raw = (
        unicodedata.normalize("NFC", text)
        .casefold()
        .replace("’", "'")
        .replace("−", "-")
    )
    raw = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in raw)
    words, raw = currency_tokens(raw)
    out = []
    entities = []
    uncertain = bool(re.search(r"[+\-]\s*(?:₹|\$|inr\b|rs\b)|\d[.,]{2,}\d", raw))
    i = 0
    while i < len(words):
        start = i
        prefix = CURRENCY.get(words[i])
        if prefix:
            i += 1
            if words[start] == "rs" and words[i : i + 1] == ["."]:
                i += 1
        w = words[i] if i < len(words) else ""
        end = i
        value = None
        if DIGIT.fullmatch(w):
            value = w.replace(",", "")
            if len(value.lstrip("-+").split(".")[0]) > 9:
                uncertain = True
            if words[start - 1 : start] and words[start - 1] in {
                "id",
                "phone",
                "otp",
                "pnr",
                "pin",
                "code",
                "account",
            }:
                uncertain = True
            end += 1
            if len(value) > 1 and value.startswith("0") and value[1].isdigit():
                uncertain = True
        elif w in VALUES:
            end = i + 1
            while end < len(words) and words[end] in NUMBER_WORDS and end - i < 20:
                end += 1
            if w in AMBIG and (end == i + 1 or words[i + 1] not in SCALE):
                end = i
            else:
                value = parse(words[i:end])
                if value is None:
                    uncertain = True
                    out.extend(words[start:end])
                    i = end
                    continue
        if value is None:
            i = start + 1
            token = words[start]
            if re.search(r"\d", token) or token in SCALE:
                uncertain = True
            if re.fullmatch(r"\p{P}", token) and token not in ("-", "+", "%", "‰"):
                continue
            out.append(token)
            continue
        suffix = CURRENCY.get(words[end]) if end < len(words) else None
        unit = prefix or suffix
        # A second marker may start the next amount, as in "₹500 ₹1000".
        following = words[end + 1] if end + 1 < len(words) else ""
        next_amount = DIGIT.fullmatch(following) or (
            following in VALUES and following not in AMBIG
        )
        if suffix and not (prefix and next_amount):
            if prefix and prefix != suffix:
                uncertain = True
            else:
                end += 1
        if unit and "." in value:
            # Exact decimal text, without rounding or changing ordinary identifiers.
            value = value.rstrip("0").rstrip(".")
        if value.startswith("+"):
            uncertain = True
        if end < len(words) and words[end] in {"point", "decimal", "दशमलव"}:
            uncertain = True
        if trace is not None:
            trace.append(
                dict(
                    tokens=words[start:end],
                    currency=unit,
                    amount=value,
                    canonical=" ".join(filter(None, [unit, value])),
                )
            )
        entities.append((unit, value))
        if unit:
            out.append(unit)
        out.append(value)
        i = end
    return out, entities, uncertain


_CLAUSE_BREAKS = {
    ",",
    ";",
    "।",
    ".",
    "?",
    "!",
    "but",
    "and",
    "aur",
    "lekin",
    "magar",
    "और",
    "लेकिन",
    "मगर",
    "आणि",
    "पण",
    "परंतु",
}


def _raw_clause_tokens(text):
    raw = (
        unicodedata.normalize("NFC", text)
        .casefold()
        .replace("’", "'")
        .replace("−", "-")
    )
    raw = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in raw)
    words, _ = currency_tokens(raw)
    return words


def polarity(tokens):
    actions = []
    for i, w in enumerate(tokens):
        w = VARIANTS.get(w, w)
        if w not in COMMANDS:
            continue
        left = tokens[max(0, i - 3) : i]
        right = tokens[i + 1 : i + 4]
        for k, t in enumerate(right):
            t = VARIANTS.get(t, t)
            if t in COMMANDS or t in _CLAUSE_BREAKS:
                right = right[:k]
                break
        for k, t in enumerate(reversed(left)):
            t = VARIANTS.get(t, t)
            if t in COMMANDS or t in _CLAUSE_BREAKS:
                left = left[len(left) - k :]
                break
        actions.append((COMMANDS[w], bool(NEG.intersection(left + right))))
    return actions


PROTECTED = (
    set(CURRENCY)
    | NUMBER_WORDS
    | NEG
    | {k for k, v in VARIANTS.items() if v in NUMBER_WORDS or v in NEG}
    | UNITS
)


def analyze(a, b, terms="", language="unknown", detected=None, diagnostics=False):
    from .context import NEGATORS, potential, review_fields

    sa, sb = script(a), script(b)
    entities = [[], []]
    x, xe, xu = canonical(a, trace=entities[0])
    y, ye, yu = canonical(b, trace=entities[1])

    # Synthetic unit codes such as inr are script-neutral.
    def lexical(words, entities):
        units = {unit for unit, _ in entities if unit}
        return [t for t in words if t not in units]

    cross = incompatible(lexical(x, xe), lexical(y, ye))
    warnings = []
    flags = []
    diagnostic = None
    scripts = set(sa["counts"]) | set(sb["counts"])
    coverage = (
        "partial"
        if scripts <= {"Latin", "Devanagari"}
        and language in {"unknown", "hi-IN", "mr-IN", "en-IN"}
        and (not detected or detected in {"unknown", "hi-IN", "mr-IN", "en-IN"})
        else "unsupported"
    )
    fields = review_fields(a, b)
    # Case folding can erase an SI prefix distinction (mg vs Mg).
    unit_conflict = bool(fields) and x == y
    if unit_conflict:
        warnings.append(
            "Structured values differ despite normalization. Check original text."
        )
    if cross:
        warnings.append(
            "Different writing systems. Experimental comparison only. Review unresolved spans."
        )
        ready = diagnostics and xlit.ready()

        def predict(word, lang, reverse):
            return xlit.propose(VARIANTS.get(word, word), lang, reverse)

        diagnostic = compare(
            a, b, language, detected, PROTECTED, predict if ready else None, ready
        )
        if not (xu or yu) and diagnostic:
            from .crossscript import apply

            apply(diagnostic, a, b)
        elif diagnostic:
            diagnostic["reasons"].append("Ambiguous numeric expression")
    if xu or yu:
        warnings.append("Ambiguous numeric expression. Check the original text.")
    if coverage == "unsupported":
        warnings.append(
            "Language-specific semantic checks unsupported. Review the original text."
        )

    def flag(kind, term, expected, heard, review=False):
        flags.append(
            dict(
                category="potential"
                if kind == "potential semantic change"
                else "user or unit"
                if kind == "marked phrase or unit"
                else "protected",
                kind=kind,
                term=term,
                expected=expected,
                heard=heard,
                status="review" if review else "confirmed",
            )
        )

    if xu or yu:
        flag("numeric expression", "ambiguous", "inspect", "original", True)
    cx, cy = Counter(xe), Counter(ye)
    identities = {}
    for unit, value in xe + ye:
        identities.setdefault(value, set()).add(unit)
    if len(xe) == len(ye) == 1 and xe != ye and xe[0][0] and ye[0][0]:
        before, after = xe[0], ye[0]
        if before[0] != after[0]:
            flag("currency", "unit", before[0], after[0], xu or yu)
        if before[1] != after[1]:
            flag("amount", "value", before[1], after[1], xu or yu)
    elif len(xe) == len(ye) == 1 and xe[0][1] == ye[0][1] and xe != ye:
        # A bare quantity is not evidence of currency. Report one identity check.
        flag(
            "currency",
            xe[0][1],
            xe[0][0] or "unspecified",
            ye[0][0] or "unspecified",
            True,
        )
    elif xe != ye:
        if cx == cy:
            flag("amount order", "association", str(xe), str(ye), True)
        else:
            for pair in dict.fromkeys(xe + ye):
                if cx[pair] == cy[pair]:
                    continue
                unit, value = pair
                kind = "amount" if unit else "number"
                if unit and not ye:
                    kind = "missing amount"
                if unit and not xe:
                    kind = "unexpected amount"
                if len(identities[value]) > 1:
                    kind = "currency"
                flag(
                    kind,
                    " ".join(filter(None, pair)),
                    cx[pair],
                    cy[pair],
                    xu or yu or not unit or None in identities[value],
                )
    elif len(xe) > 1 and x != y:
        flag("amount association", "recipients", len(xe), len(ye), True)
    route = detected if language in (None, "unknown") else language
    classes = NEGATORS.get((route or "").split("-")[0], {})

    def particles(words):
        return [classes[t] for t in words if t in classes]

    nx, ny = [sum(t in NEG for t in seq) for seq in (x, y)]
    px, py = polarity(_raw_clause_tokens(a)), polarity(_raw_clause_tokens(b))
    if nx != ny:
        flag("negation", "polarity", nx, ny, True)
        if [cmd for cmd, _ in px] != [cmd for cmd, _ in py]:
            flag("command or scope", "actions", str(px), str(py), True)
    elif particles(x) != particles(y):
        flag("negation", "particle class", str(particles(x)), str(particles(y)), True)
        if [cmd for cmd, _ in px] != [cmd for cmd, _ in py]:
            flag("command or scope", "actions", str(px), str(py), True)
    elif px != py:
        flag("command or scope", "actions", str(px), str(py), True)

    for field in fields:
        flag(field, "structured value", "reference", "changed format or value", True)
    if not cross and potential(x, y):
        flag(
            "potential semantic change",
            "long lexical substitution",
            "review",
            "domain unknown",
            True,
        )
    checks = [canonical(t)[0] for t in terms.split(",") if t.strip()]
    if xe or ye:
        checks.extend(
            [w]
            for w in "am pm kg g ml km cm mg january february march april may june july august september october november december".split()
        )
    for phrase in checks:
        if not phrase:
            continue
        counts = [
            sum(seq[i : i + len(phrase)] == phrase for i in range(len(seq)))
            for seq in (x, y)
        ]
        if counts[0] != counts[1]:
            flag("marked phrase or unit", " ".join(phrase), *counts, True)
    # Canonical or projected tokens can lose case-sensitive distinctions.
    if (
        diagnostic
        and diagnostic.get("score", {}).get("errors") == 0
        and any(f["category"] == "protected" for f in flags)
    ):
        diagnostic.pop("score")
        diagnostic["reasons"].append("Protected value conflict")
        warnings.append("Experimental score withheld. Review protected values.")
    if diagnostic:
        diagnostic["protectedFlags"] = sum(f["category"] == "protected" for f in flags)
    exact_match = a == b
    if exact_match:
        comparison_coverage = "exact"
    elif cross and diagnostic:
        if diagnostic.get("total") is None:
            comparison_coverage = "unavailable"
        elif diagnostic.get("unresolved", 0) > 0:
            comparison_coverage = "partial"
        else:
            comparison_coverage = "proposed"
    elif not cross and x == y and not (xu or yu or unit_conflict):
        comparison_coverage = "canonical-equal"
    elif not x:
        comparison_coverage = "missing-reference"
    else:
        comparison_coverage = "lexical"
    if coverage == "unsupported":
        coverage_note = (
            "Exact text match; language-specific semantic checks unavailable."
            if exact_match
            else "Language-specific semantic checks unavailable for this language or script."
        )
    elif exact_match:
        coverage_note = "Exact text match (no semantic discrepancy possible). Rule-based semantic checks cover numbers, currency, negation, selected commands, dates, units and identifiers for hi/mr/en only."
    elif comparison_coverage == "canonical-equal":
        coverage_note = "Canonical tokens match. Rule-based semantic checks cover numbers, currency, negation, selected commands, dates, units and identifiers for hi/mr/en only."
    elif cross:
        unres = (diagnostic or {}).get("unresolved")
        total = (diagnostic or {}).get("total")
        coverage_note = (
            f"Cross-script comparison has {unres} unresolved of {total} columns (experimental, not validated accuracy). Rule-based semantic checks are partial for hi/mr/en."
            if total is not None
            else "Cross-script comparison withheld or incomplete. Rule-based semantic checks are partial for hi/mr/en."
        )
    else:
        coverage_note = "Rule-based semantic checks cover numbers, currency, negation, selected commands, dates, units and identifiers for hi/mr/en only."
    return dict(
        scripts=[sa, sb],
        scriptMismatch=cross,
        warnings=warnings,
        risks=flags,
        enhancedRef=" ".join(x),
        enhancedText=" ".join(y),
        available=bool(x) and not (cross or xu or yu or unit_conflict),
        semanticCoverage=coverage,
        exactMatch=exact_match,
        comparisonCoverage=comparison_coverage,
        semanticCoverageNote=coverage_note,
        diagnostic=diagnostic,
        processingMode="experimental"
        if cross
        else "review"
        if xu or yu or unit_conflict or not x
        else "unicode",
        entities=entities,
    )
