"""Independent, literal-first text processing. Predictions never enter score()."""

import unicodedata
from functools import lru_cache

import regex as re
from rapidfuzz.distance import Levenshtein

from . import xlit
from .context import NEGATORS
from .provider import LANG

VERSION = "multilingual-9"
CONTEXT = "v10-context-1"
TESTED = dict(
    hi="Devanagari",
    mr="Devanagari",
    bn="Bengali",
    gu="Gujarati",
    pa="Gurmukhi",
    ta="Tamil",
    te="Telugu",
    kn="Kannada",
    ml="Malayalam",
)
CAPABILITIES = {
    code: dict(
        provider=True,
        unicodeLexical=True,
        segmentation="whitespace only",
        romanToNative="experimental" if code[:2] in TESTED else "unsupported",
        nativeToRoman="experimental" if code[:2] in TESTED else "unsupported",
        codeSwitching="unvalidated",
        numbers="partial" if code[:2] in {"hi", "mr", "en"} else "decimal digits",
        currency="explicit markers only",
        negation="partial" if code[:2] in {"hi", "mr", "en"} else "unsupported",
    )
    for code in LANG
    if code != "unknown"
}
SCRIPTS = "Latin Devanagari Bengali Gujarati Gurmukhi Tamil Telugu Kannada Malayalam Oriya Arabic Han Hangul Hiragana Katakana Cyrillic Greek Sinhala Ol_Chiki Meetei_Mayek Thai Hebrew Myanmar Tibetan Khmer Ethiopic Armenian Georgian Lao Syriac Thaana".split()
PATTERNS = {s: re.compile(rf"\p{{Script={s}}}") for s in SCRIPTS}
COMMON = re.compile(r"[\p{Common}\p{Inherited}]")
SPAN = re.compile(r"[\p{L}\p{M}\d_]+(?:[’'.:/,-][\p{L}\p{M}\d_]+)*|[\p{Sc}%‰+-]|\X")
UNITS = set(
    "am pm kg g ml km cm mg mm m l kg kmph percent percentage january february march april may june july august september october november december".split()
)


IDENTIFIER_MARKERS = set("otp id pnr account pin phone code".split())


@lru_cache(maxsize=2048)
def family(c):
    if not c.isalpha() or COMMON.fullmatch(c):
        return None
    for name, pat in PATTERNS.items():
        if pat.fullmatch(c):
            return "Odia" if name == "Oriya" else name
    return unicodedata.name(c, "Unknown").split()[0].title()


def script(text):
    counts = {}
    for c in text:
        name = family(c)
        if name:
            counts[name] = counts.get(name, 0) + 1
    return dict(
        latin=counts.get("Latin", 0),
        devanagari=counts.get("Devanagari", 0),
        other=sum(n for k, n in counts.items() if k not in ("Latin", "Devanagari")),
        counts=counts,
    )


def token_script(w):
    return "+".join(sorted(script(w)["counts"])) or "Common"


# Indic final closed syllables can spell a reduced vowel implicitly or with
# an explicit e sign. Only scripts with inherent vowels are eligible.
E_SIGN = {
    "Devanagari": "े",
    "Bengali": "ে",
    "Gujarati": "ે",
    "Gurmukhi": "ੇ",
    "Kannada": "ೆ",
    "Malayalam": "െ",
    "Telugu": "ె",
}


def loan_reading(word, lang, source):
    """One native token only. Never search against the other transcript."""
    if source not in E_SIGN or len(word) < 3 or len(word) > 24:
        return None
    if not re.fullmatch(r"\p{Indic_Syllabic_Category=Consonant}{2}", word[-2:]):
        return None
    explicit = word[:-1] + E_SIGN[source] + word[-1]
    # Require agreement across both native spellings and a reverse cycle.
    observed = xlit.alternatives(word, lang, True)
    expanded = xlit.alternatives(explicit, lang, True)
    if not expanded:
        return None
    # Freeze one predicted spelling. Only trim a repeated final consonant
    # if the shorter spelling is independently predicted for both forms.
    candidate = re.sub(r"([bcdfghjklmnpqrstvwxyz])\1$", r"\1", expanded[0])
    if not re.fullmatch(
        "[a-z]{2,}[bcdfghjklmnpqrstvwxyz]e[bcdfghjklmnpqrstvwxyz]", candidate
    ):
        return None
    if candidate not in observed or candidate not in expanded[:2]:
        return None
    cycle = xlit.alternatives(candidate, lang, False)
    if cycle and cycle[0] == explicit and word in cycle:
        return candidate
    return None


_EN_FUNCTION = set(
    "the and for with from that this have been will would could should about please morning afternoon evening tonight today tomorrow office meeting update updated timing traffic message call email schedule reschedule cancel delete send transfer book stop allow deny confirm report review deadline project laptop charger charge notice service school file phone coffee hotel reverse rivers reset".split()
)
_INDIC_ROMAN_SUFFIXES = (
    "unga",
    "ungi",
    "enge",
    "karna",
    "karni",
    "karne",
    "wala",
    "wali",
    "wale",
    "chya",
    "madhe",
    "honar",
    "ahe",
    "aahe",
)
_INDIC_ROMAN_TOKENS = set(
    "aaj aajkal kal parso udya main mai mujhe mera meri mere meraa tumhara hamara aapka aapke kyunki kyonki kyuki bahut zyada thoda hai hain tha thi the karo karna karni kar dena dega de rahe raha rahi gaya gayi gaye aur lekin magar par nahi nahin mat nako naka nahiye ani pan mhanun majhya mazhya tumhala mala tula var chi cha che ho nahiye khup khoop".split()
)
_EN_CLUSTERS = re.compile(
    r"^(?:pl|tr|dr|pr|br|cr|cl|fl|gl|bl|st|sk|sc|sp|sl|sm|sn|sw|tw|wr|kn|wh|sch)|(?:ing|tion|sion|ment|ness|able|ible|dule|age|ange|ice|ise|ize|ous|ful|less|ed|ly)$"
)
_INDIC_DIGRAPHS = re.compile(r"(?:kh|gh|chh|jh|bh|dh|aa|ee|oo|ii|uu)")
_DEV_LOAN_CHARS = re.compile(r"[ऑॉऍॅॲ]")


def token_language_hint(word, normalized, source, guard):
    """Single-sided language/role cue for diagnostics. Never inspects the opposite text."""
    if guard:
        return "protected"
    if source == "Devanagari":
        if _DEV_LOAN_CHARS.search(normalized):
            return "devanagari-loan"
        return "devanagari"
    if source != "Latin":
        return "other-script"
    if normalized in _INDIC_ROMAN_TOKENS and normalized in {
        "main",
        "par",
        "do",
        "me",
        "to",
        "he",
        "in",
        "is",
        "no",
        "so",
        "or",
        "kar",
    }:
        return "latin-ambiguous"
    if normalized in _INDIC_ROMAN_TOKENS or normalized.endswith(_INDIC_ROMAN_SUFFIXES):
        return "latin-indic"
    if re.search(r"(?:sch|tch|dge|dg[eiy]|ph|qu|ck|x|w)", normalized):
        return "latin-english"
    if _EN_CLUSTERS.search(normalized) and not _INDIC_DIGRAPHS.search(normalized):
        return "latin-english"
    if _INDIC_DIGRAPHS.search(normalized):
        return "latin-indic"
    return "latin-ambiguous"


def process(text, language, protected, predict=None, *, loan=False):
    """One side only. Offsets are Python Unicode code points. Cache dies with the call."""
    language = language or "unknown"
    lang = language.split("-")[0]
    target = TESTED.get(lang)
    spans = []
    cache = {}
    readings = {}
    endings = {}
    for m in SPAN.finditer(text):
        word = m[0]
        if word.isspace() or (re.fullmatch(r"\p{P}", word) and word not in "%‰-"):
            continue
        source = token_script(word)
        normalized = unicodedata.normalize("NFC", word).casefold().replace("’", "'")
        previous = spans[-1] if spans else None
        identifier = bool(
            previous
            and previous["original"].casefold() in IDENTIFIER_MARKERS
            and re.fullmatch(r"[A-Z0-9_-]{2,}", word)
        )
        guard = (
            identifier
            or normalized in protected
            or (
                normalized in IDENTIFIER_MARKERS
                and re.match(r"[\s:#-]*[+\d]", text[m.end() :])
            )
            or normalized in UNITS
            or not re.fullmatch(r"[\p{L}\p{M}]+", word)
        )
        reverse = source != "Latin"
        reason = None
        proposal = None
        loanword = None
        if guard:
            method = "protected"
        elif lang == "en" and source == "Latin":
            method = "literal"
        elif language == "unknown":
            method = "literal"
            reason = "ambiguous language"
        elif not target or source not in ("Latin", target):
            method = "literal"
            reason = "unsupported language or script"
        elif predict is None:
            method = "literal"
            reason = "model unavailable"
        else:
            method = "native-to-roman" if reverse else "roman-to-native"
            key = (xlit.REVISION, VERSION, lang, method, normalized)
            if key not in cache and len(cache) < 96:
                try:
                    candidate = predict(normalized, lang, reverse)
                    if candidate and token_script(candidate) != (
                        "Latin" if reverse else target
                    ):
                        candidate = None
                    cache[key] = (
                        candidate,
                        "unverified language or spelling"
                        if candidate
                        else "unsupported input",
                    )
                except Exception:
                    cache[key] = (None, "processing failure")
                    predict = None
            proposal, reason = cache.get(key, (None, "diagnostic resource limit"))
            if loan and reverse and proposal:
                if key not in readings and len(readings) < 32:
                    try:
                        readings[key] = loan_reading(normalized, lang, source)
                    except Exception:
                        readings[key] = None
                loanword = readings.get(key)
        # Select a shorter spelling only when the native final vowel and
        # a second independent model decoding support it.
        if (
            loan
            and reverse
            and proposal
            and source == "Devanagari"
            and normalized.endswith("ा")
            and proposal.endswith("aa")
            and len(proposal) >= 6
        ):
            if key not in endings and len(endings) < 24:
                try:
                    endings[key] = (
                        proposal[:-1]
                        if proposal[:-1]
                        in xlit.alternatives(normalized, lang, True)[:3]
                        else None
                    )
                except Exception:
                    endings[key] = None
        spans.append(
            dict(
                identifier=identifier,
                scriptSwitch=bool(
                    previous
                    and source != "Common"
                    and previous["script"] not in ("Common", source)
                ),
                negator=NEGATORS.get(lang, {}).get(normalized),
                finalVowel=endings.get(key) if proposal else None,
                tokenLang=token_language_hint(word, normalized, source, guard),
                original=word,
                start=m.start(),
                end=m.end(),
                script=source,
                language=language,
                method=method,
                proposal=proposal,
                loanReading=loanword,
                ambiguous=bool(reason),
                supported=reason is None or bool(proposal),
                reason=reason,
                revision=xlit.REVISION,
                policy=VERSION,
            )
        )
    return spans


def alignment(a, b):
    """Count literal alignment columns only. Never remove unresolved columns."""
    pairs = []
    for op, i, j, k, stop in Levenshtein.opcodes(a, b):
        for n in range(max(j - i, stop - k)):
            pairs.append(
                (i + n if i + n < j else None, k + n if k + n < stop else None, op)
            )
    return pairs


def incompatible(a, b):
    left, right = script(" ".join(a))["counts"], script(" ".join(b))["counts"]
    if left and right and left.keys() != right.keys():
        return True
    return any(
        op == "replace"
        and token_script(a[i]) != token_script(b[j])
        and "Common" not in (token_script(a[i]), token_script(b[j]))
        for i, j, op in alignment(a, b)
    )


def compare(a, b, language, detected, protected, predict, ready):
    # Audio language is run metadata, never inferred from the opposite text.
    explicit = language not in (None, "unknown")
    route = (
        language if explicit else detected if detected in CAPABILITIES else "unknown"
    )
    origin = (
        "configured" if explicit else "audio" if route != "unknown" else "undetermined"
    )
    x = process(a, route, protected, predict, loan=ready)
    y = process(b, route, protected, predict, loan=ready)

    # A raw alignment cannot supply canonical counts when scoring is withheld.
    return dict(
        status="experimental",
        language=route,
        routeSource=origin,
        revision=xlit.REVISION,
        policy=VERSION,
        evidenceVersion="review-2",
        modelReady=ready
        and not any(t["reason"] == "processing failure" for seq in (x, y) for t in seq),
        coverage="unavailable",
        comparable=None,
        literal=None,
        total=None,
        unresolved=None,
        ambiguous=sum(t["ambiguous"] for seq in (x, y) for t in seq),
        differences=None,
        proposed=None,
        insertions=None,
        deletions=None,
        reasons=sorted({t["reason"] for seq in (x, y) for t in seq if t["reason"]}),
        spans=[x, y],
        columns=None,
    )
