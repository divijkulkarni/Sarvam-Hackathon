"""Local, bounded comparison rules. Never feed canonical text to a provider."""

import unicodedata
from collections import Counter

import regex as re

VERSION = "multilingual-1"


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
        "inr": "₹ inr rs rupee rupees रुपये रुपए रूपये रुपया rupaye",
        "usd": "$ usd dollar dollars",
        "eur": "€ euro euros",
        "gbp": "£ gbp pounds",
    }
)
VARIANTS = {"हज़ार": "हजार", "पांच": "पाँच", "पन्द्रह": "पंद्रह", "नही": "नहीं", "कैंसिल": "कैंसल"}
ROMAN = dict(
    zip(
        "kal morning mujhe pune se mumbai ki ticket book karni hai budget aur return cancel mat karna nahi nahin".split(),
        "कल मॉर्निंग मुझे पुणे से मुंबई की टिकट बुक करनी है बजट और रिटर्न कैंसल मत करना नहीं नहीं".split(),
        strict=True,
    )
)
NEG = set(
    "not no never don't cannot can't without नहीं मत ना न नाही नको नका नये nahi nahin mat na nako naka".split()
)
COMMANDS = groups(
    {
        "cancel": "cancel कैंसल रद्द",
        "book": "book बुक",
        "pay": "pay भुगतान भरा",
        "transfer": "transfer ट्रांसफर",
        "delete": "delete हटाओ डिलीट",
        "send": "send भेजना भेजो पाठवा",
        "stop": "stop रोको थांबा",
        "allow": "allow अनुमति परवानगी",
        "deny": "deny मना नकार",
    }
)
TOKEN = re.compile(
    r"[+\-−]?\d+(?:[.,:/\-]\d+)*[\p{L}\p{M}]*|[\p{L}\p{M}\d]+(?:'[\p{L}]+)?|\p{Sc}|[^\s]"
)
DIGIT = re.compile(
    r"[+-]?(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?:\.\d+)?"
)
AMBIG = {"do", "teen", "तेरा"}


def script(text):
    letters = [c for c in text if c.isalpha()]
    n = len(re.findall(r"\p{Devanagari}", "".join(letters)))
    latin = len(re.findall(r"\p{Latin}", "".join(letters)))
    return dict(latin=latin, devanagari=n, other=len(letters) - latin - n)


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


def canonical(text, cross=False, trace=None):
    raw = (
        unicodedata.normalize("NFC", text)
        .casefold()
        .replace("’", "'")
        .replace("−", "-")
    )
    raw = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in raw)
    words = [VARIANTS.get(w, w) for w in TOKEN.findall(raw)]
    out = []
    entities = []
    uncertain = bool(re.search(r"[+\-]\s*(?:₹|\$|inr\b|rs\b)|\d[.,]{2,}\d", raw))
    unmapped = False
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
            if re.fullmatch(r"\p{P}", token) and token not in ("-", "+"):
                continue
            if (
                cross
                and re.search("[a-z]", token)
                and token not in ROMAN
                and token not in CURRENCY
            ):
                unmapped = True
            out.append(ROMAN.get(token, token) if cross else token)
            continue
        suffix = CURRENCY.get(words[end]) if end < len(words) else None
        unit = prefix or suffix
        if suffix and not prefix:
            end += 1
        if prefix and suffix and prefix != suffix:
            uncertain = True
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
    return out, entities, uncertain, unmapped


def polarity(tokens):
    actions = []
    for i, w in enumerate(tokens):
        if w not in COMMANDS:
            continue
        left = tokens[max(0, i - 3) : i]
        right = tokens[i + 1 : i + 4]
        for k, t in enumerate(right):
            if t in COMMANDS or t in {"but", "and", "और", "लेकिन"}:
                right = right[:k]
                break
        for k, t in enumerate(reversed(left)):
            if t in COMMANDS or t in {"but", "and", "और", "लेकिन"}:
                left = left[len(left) - k :]
                break
        actions.append((COMMANDS[w], bool(NEG.intersection(left + right))))
    return actions


def analyze(a, b, terms=""):
    sa, sb = script(a), script(b)

    def share(s):
        return s["latin"] / max(1, s["latin"] + s["devanagari"])

    cross = bool(
        (sa["latin"] and sb["devanagari"] or sb["latin"] and sa["devanagari"])
        and abs(share(sa) - share(sb)) >= 0.35
    )
    entities = [[], []]
    x, xe, xu, xm = canonical(a, cross, entities[0])
    y, ye, yu, ym = canonical(b, cross, entities[1])
    warnings = []
    flags = []
    if sa["other"] or sb["other"]:
        warnings.append("Limited script coverage. Enhanced scoring unavailable.")
    if cross:
        warnings.append(
            "Different writing systems can inflate lexical errors. Review the script mapping before interpreting WER or a threshold crossing."
        )
    if xu or yu:
        warnings.append("Ambiguous numeric expression. Check the original text.")
    unsupported = bool(sa["other"] or sb["other"] or (cross and (xm or ym)))
    if unsupported:
        warnings.append("Enhanced comparison unavailable for unmapped words.")

    def flag(kind, term, expected, heard, review=False):
        flags.append(
            dict(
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
    nx, ny = [sum(t in NEG for t in seq) for seq in (x, y)]
    if nx != ny:
        flag("negation", "polarity", nx, ny, True)
    elif polarity(x) != polarity(y):
        flag("command or scope", "actions", str(polarity(x)), str(polarity(y)), True)
    checks = [canonical(t, cross)[0] for t in terms.split(",") if t.strip()]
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
    return dict(
        scripts=[sa, sb],
        scriptMismatch=cross,
        warnings=warnings,
        risks=flags,
        enhancedRef=" ".join(x),
        enhancedText=" ".join(y),
        available=not unsupported and not (xu or yu),
        entities=entities,
    )
