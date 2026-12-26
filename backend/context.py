"""Single-input protected spans. No learned equivalence for these fields."""

import unicodedata

import regex as re

NEGATORS = {
    "hi": {
        "nahi": "nahin",
        "nahin": "nahin",
        "नहीं": "nahin",
        "नही": "nahin",
        "मत": "mat",
        "mat": "mat",
    },
    "mr": {
        "नाही": "nahi",
        "nahi": "nahi",
        "नका": "naka",
        "naka": "naka",
        "नको": "nako",
        "nako": "nako",
    },
}
PATTERNS = {
    "date": r"(?<!\d)\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}(?!\d)",
    "time": r"(?<!\d)\d{1,2}:\d\d(?::\d\d)?(?!\d)",
    "phone": r"(?<!\w)\+?\d(?:[ -]?\d){9,14}(?!\w)",
    "identifier": r"(?<!\w)(?=[\w-]*\d)(?=[\w-]*\p{L})[\w-]+(?!\w)",
    "quantity": r"(?i)(?<!\w)[+−-]?(?:\d+(?:\.\d+)?|\.\d+)\s*(?:kg|mg|[µμnu]g|g|km|cm|mm|ml|l|m|[mkµμnu]?[wav]|am|pm|%|‰)(?!\w)",
}


def fields(text):
    text = "".join(
        str(unicodedata.decimal(c)) if c.isdecimal() else c
        for c in unicodedata.normalize("NFC", text)
    )
    result = {
        k: [re.sub(r"\s+", "", m[0]) for m in re.finditer(pattern, text)]
        for k, pattern in PATTERNS.items()
    }
    # Preserve original case after an explicit identifier marker.
    result["identifier"].extend(
        re.findall(
            r"(?i:\b(?:id|pnr|otp|pin|code)\b)[\s:#-]+([A-Za-z_-]{2,64})(?!\w)", text
        )
    )
    return result


def review_fields(a, b):
    x, y = fields(a), fields(b)
    return [k for k in x if x[k] != y[k]]


def potential(x, y):
    # Long unmatched content spans deserve review. This is not a domain classifier.
    from rapidfuzz.distance import Levenshtein

    return sum(
        1
        for op, i, j, k, end in Levenshtein.opcodes(x, y)
        if op == "replace"
        and any(len(t) >= 8 and t.isalpha() for t in x[i:j])
        and any(len(t) >= 8 and t.isalpha() for t in y[k:end])
    )
