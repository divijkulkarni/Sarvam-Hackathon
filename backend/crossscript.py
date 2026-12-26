"""Policy-based cross-script WER and romanized CER. Not validated accuracy."""

import unicodedata

import regex as re

from . import xlit
from .metrics import score as text_score
from .multilingual import CURRENCY, NEG, VARIANTS, canonical
from .routing import CONTEXT, E_SIGN, VERSION, token_script

C = dict(
    zip(
        "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
        "k kh g gh n ch chh j jh n T Th D Dh N t th d dh n p ph b bh m y r l v sh Sh s h L".split(),
    )
)
V = dict(zip("अआइईउऊएऐओऔऑऍॲऋ", "a aa i ee u oo e ai o au o ae ae ri".split()))
M = dict(zip("ािीुूृेैोौॉॅ", "aa i ee u oo ri e ai o au o ae".split()))


def sound(word, *, preserve_open_o=False):
    """Deterministic Devanagari reading. Vowel length is folded only word-finally."""
    if not re.search(r"\p{Devanagari}", word):
        return word
    vmap = {**V, "ऑ": "O"} if preserve_open_o else V
    mmap = {**M, "ॉ": "O"} if preserve_open_o else M
    out = ""
    for i, c in enumerate(word):
        nxt = word[i + 1 : i + 2]
        if c in C:
            out += C[c]
            if nxt and nxt not in mmap and nxt not in "़्":
                out += "a"
        elif c == "़":
            out = re.sub("ph$", "f", re.sub("j$", "z", re.sub("Dh?$", "R", out)))
            if nxt and nxt not in mmap and nxt != "्":
                out += "a"
        elif c in "ंँ":
            out += "m" if nxt and nxt in "पफबभम" else "n"
        elif c != "्":
            out += vmap.get(c) or mmap.get(c) or c
    out = re.sub(r"(?<=[aeiouO][^aeiouO])a(?=[^aeiouO][aeiouO])", "", out)
    return re.sub(
        r"(aa|ee|oo)$", lambda m: {"aa": "a", "ee": "i", "oo": "u"}[m[0]], out
    )


def fold_nukta(word):
    """Collapse common Devanagari nukta distinctions for corroborated long-word checks only."""
    return (
        word.replace("ज़", "ज")
        .replace("फ़", "फ")
        .replace("क़", "क")
        .replace("ख़", "ख")
        .replace("ग़", "ग")
    )


def indic_loan_key(dev_word):
    """Single-sided Devanagari phonetic skeleton preserving open-O (ॉ/ऑ -> O) vs
    close-O (ो/ओ -> o), without folding internal aa->a so Hindi minimal pairs stay apart."""
    s = sound(dev_word, preserve_open_o=True)
    s = "".join(ch if ch == "O" else ch.lower() for ch in s)
    s = re.sub(r"ph", "f", s)
    s = re.sub(r"ee|ii", "i", s)
    s = re.sub(r"oo|uu", "u", s)
    return re.sub(r"([bcdfgklmnprstz])\1", r"\1", s)


def indic_uv_key(word):
    """Long-word (len >= 6) high-vowel folding only; preserves internal aa vs a."""
    if len(word) < 6 or not re.fullmatch(r"[a-z]+", word):
        return word
    w = spelling(word)
    w = re.sub(r"uu", "u", w)
    w = re.sub(r"ii", "i", w)
    return re.sub(r"(aa|ee|oo)$", lambda m: {"aa": "a", "ee": "i", "oo": "u"}[m[0]], w)


def english_loan_forms(word):
    """Derive systematic Indian-English phonetic skeletons for a Latin token.
    Excludes the raw input spelling so unmotivated Indic pairs cannot match."""
    if len(word) < 4 or not re.fullmatch(r"[a-z]+", word):
        return set()
    forms = {word}

    def expand(pat, repls):
        nonlocal forms
        nxt = set()
        for f in forms:
            if re.search(pat, f):
                for r in repls:
                    nxt.add(re.sub(pat, r, f))
            else:
                nxt.add(f)
        if len(nxt) <= 32:
            forms = nxt

    expand(r"^wr", ["r"])
    expand(r"^kn", ["n"])
    expand(r"^wh", ["w"])
    expand(r"^ps(?=[aeiou])", ["s"])
    expand(r"tch", ["ch"])
    expand(r"dge$", ["j"])
    expand(r"dg(?=[eiy])", ["j"])
    expand(r"tion$", ["shan"])
    expand(r"sion$", ["shan", "zhan"])
    expand(r"ture$", ["char"])
    expand(r"ange$", ["enj"])
    expand(r"age$", ["ej"])
    expand(r"sch(?=[aeiou])", ["sk", "sh"])
    expand(r"ph", ["f"])
    expand(r"qu", ["kw", "k"])
    expand(r"ck", ["k"])
    expand(r"c(?=[eiy])", ["s"])
    expand(r"c(?!h)", ["k"])
    expand(r"x", ["ks"])
    nxt = set(forms)
    for f in forms:
        if len(f) >= 4 and f.endswith("e") and not f.endswith(("ee", "ie", "ye", "le")):
            if re.search(r"(?<![aeiou])a([^aeiou])e$", f):
                nxt.add(re.sub(r"a([^aeiou])e$", r"e\1", f))
            elif re.search(r"([dtlnmcbfpg])u([^aeiou])e$", f):
                nxt.add(re.sub(r"u([^aeiou])e$", r"yu\1", f))
                nxt.add(re.sub(r"u([^aeiou])e$", r"u\1", f))
            elif re.search(r"i([^aeiou])e$", f):
                if f.endswith(("ice", "ive", "ine", "ite", "ise")):
                    nxt.add(re.sub(r"i([^aeiou])e$", r"i\1", f))
                if f.endswith(("ile", "ime", "ine", "ite", "ive", "ice", "ide", "ike")):
                    nxt.add(re.sub(r"i([^aeiou])e$", r"ai\1", f))
            elif re.search(r"o([^aeiou])e$", f):
                nxt.add(re.sub(r"o([^aeiou])e$", r"o\1", f))
            elif re.search(r"(?:ee|ea|oo|au|oi|ou)(?:[szcgvpktdmn])e$", f):
                nxt.add(f[:-1])
                if re.search(r"(?:ee|ea|oo|au|oi|ou)se$", f):
                    nxt.add(f[:-2] + "z")
                    nxt.add(f[:-2] + "j")
        if f.endswith("dule"):
            nxt.add(f[:-4] + "dyul")
            nxt.add(f[:-4] + "dul")
    forms = nxt
    expand(r"^re(?=[^aeiou])", ["re", "ri"])
    # Open-O in closed English syllables (office, coffee, call) without collapsing note/not.
    expand(r"(?<![aeiou])o(?=(?:ff|ll|ss|tt|ck)|[fslk](?!e$))", ["O", "o"])
    expand(r"all$", ["Ol"])
    expand(
        r"^(tr|dr|pr|br|kr|pl|fl|bl|kl|gl|m|b|p|f|k|t|d|h|s)a(?=[bcdfgklmnpstz])",
        [r"\1a", r"\1ae"],
    )
    out = set()
    for f in forms:
        w = f
        if len(word) >= 6:
            w = re.sub(r"ee|ea", "i", w)
            w = re.sub(r"oo", "u", w)
            w = re.sub(r"au|aw", "o", w)
        w = re.sub(r"([bcdfgklmnprstz])\1", r"\1", w)
        if w != word:
            out.add(w)
    return out


def spelling(word):
    """Restricted spelling evidence for a model-supported long word only."""
    if len(word) < 5 or not re.fullmatch("[a-z]+", word):
        return word
    word = re.sub("ph", "f", word)
    word = re.sub("ck|c(?=[aou])", "k", word)
    word = re.sub("ee|ea", "i", word)
    word = re.sub("oo", "u", word)
    return re.sub(r"([bcdfgklmnprst])\1", r"\1", word)


def projection(word, predictions, loans=None, context=None):
    """One fixed Roman projection per token, before alignment."""
    script = token_script(word)
    guess = predictions.get(word)
    reading = sound(word).lower()
    protected = bool(re.search(r"\d", word) or word in CURRENCY or word in NEG)
    roman = reading
    # Preserve short Devanagari vowel contrasts even when the model collapses them.
    if (
        not protected
        and script != "Latin"
        and guess
        and (script != "Devanagari" or len(reading) >= 5)
    ):
        roman = guess
    loan = (loans or {}).get(word) if not protected else None
    neg, ending = (context or {}).get(word, (None, None))
    return (
        word,
        script,
        guess,
        reading,
        neg or ending or loan or roman,
        loan,
        neg,
        ending,
    )


def evidence(left, right):
    a, sa = left[:2]
    b, sb = right[:2]
    if a == b:
        return "confirmed"
    if any(re.search(r"\d", w) or w in CURRENCY for w in (a, b)) or (a in NEG) != (
        b in NEG
    ):
        return "different"
    if sa == sb or "Common" in (sa, sb):
        return "different"
    if "Latin" not in (sa, sb):
        return "unresolved"
    latin, native = (left, right) if sa == "Latin" else (right, left)
    word, _, forward = latin[:3]
    original, script, back, reading, _, loan, neg, ending = native
    if neg or latin[6]:
        return "polarity" if neg and neg == latin[6] else "different"
    if ending == word and forward == original:
        return "vowel"
    if script == "Devanagari" and reading == word:
        return "reading"
    if forward == original and back == word:
        return "model"
    if (
        loan == word
        and script in E_SIGN
        and forward == original[:-1] + E_SIGN[script] + original[-1]
    ):
        return "loan"
    # A written glide may bridge two vowels in Roman spelling.
    if forward and back and len(word) >= 5 and script == "Devanagari":
        # Intervocalic y before e can be represented by either ये or ए.
        def glide(w):
            return re.sub(r"(?<=[अआइईउऊािीुू])ये", "ए", w)

        if (
            glide(forward) == glide(original)
            and re.sub(r"(?<=[aeiou])y(?=e)", "", word) == back
        ):
            return "corroborated"
    # A spelling variant alone or a one-way proposal alone never suffices.
    if len(word) >= 5 and word not in NEG and original not in NEG:
        if forward == original and back and spelling(back) == spelling(word):
            return "corroborated"
        if (
            back == word
            and script == "Devanagari"
            and spelling(reading) == spelling(word)
        ):
            return "corroborated"
    return "unresolved"


def kind(r, h, proposals):
    return evidence(projection(r, proposals[0]), projection(h, proposals[1]))


def align(x, y, table, free, trace=True):
    """Rolling edit rows and optional byte backpointers. Prefer supported ties."""
    n = len(y)
    stride = len(x) + n + 1
    prev = [j * stride for j in range(n + 1)]
    links = [bytearray(n + 1) for _ in range(len(x) + 1)] if trace else None
    for i, row in enumerate(table, 1):
        cur = [i * stride]
        for j, k in enumerate(row, 1):
            diagonal = prev[j - 1] + (-1 if k in free else stride)
            delete = prev[j] + stride
            insert = cur[-1] + stride
            cost = min(diagonal, delete, insert)
            cur.append(cost)
            if trace:
                links[i][j] = 0 if cost == diagonal else 1 if cost == delete else 2
        prev = cur
    path = []
    i, j = len(x), n
    while trace and (i or j):
        move = links[i][j] if i and j else 1 if i else 2
        i -= move != 2
        j -= move != 1
        path.append(
            [
                x[i] if move != 2 else None,
                y[j] if move != 1 else None,
                "deleted" if move == 1 else "inserted" if move == 2 else table[i][j],
            ]
        )
    return (prev[-1] + stride - 1) // stride, path[::-1]


def tokens(text, spans):
    """Canonical tokens with source offsets. Amount phrases are grouped first."""
    out, i = [], 0
    while i < len(spans):
        raw = spans[i]["original"]
        if spans[i].get("identifier") or (
            re.search(r"\d", raw) and re.search(r"\p{L}", raw)
        ):
            out.append((raw, spans[i]["start"], spans[i]["end"], raw))
            i += 1
            continue
        for j in range(min(len(spans), i + 10), i, -1):
            start, end = spans[i]["start"], spans[j - 1]["end"]
            trace = []
            words = canonical(text[start:end], trace)[0]
            single = len(trace) == 1 and words == trace[0]["canonical"].split()
            if single or j == i + 1:
                break
        out += [(w, start, end, text[start:end]) for w in words]
        i = j
    return out


SUPPORTED = (
    "confirmed",
    "reading",
    "model",
    "corroborated",
    "loan",
    "loan_phonetic",
    "orthographic",
    "polarity",
    "vowel",
)
LABEL = dict(
    confirmed="literal",
    reading="proposed",
    model="proposed",
    corroborated="proposed",
    loan="proposed",
    loan_phonetic="proposed",
    orthographic="proposed",
    polarity="proposed",
    vowel="proposed",
    different="lexical difference",
)


def predictions(spans):
    # Normalize each source token with the same orthographic rules as canonical().
    out = {}
    for t in spans:
        if t["proposal"]:
            original = unicodedata.normalize("NFC", t["original"]).casefold()
            proposed = unicodedata.normalize("NFC", t["proposal"]).casefold()
            out[VARIANTS.get(original, original)] = VARIANTS.get(proposed, proposed)
    return out


def _corroborate_unresolved(table, prepared, lang, model_ready):
    """Upgrade eligible unresolved Latin–Devanagari loanword/orthographic pairs using
    single-sided G2P rules and bounded IndicXlit beam corroboration.
    Never modifies protected tokens, numbers, currency, negation or identifiers."""
    beam_cache = {}
    if not model_ready or lang not in {"hi", "mr"}:
        return beam_cache

    def beam(word, reverse):
        key = (word, reverse)
        if key not in beam_cache:
            if len(beam_cache) >= 24:
                return None
            try:
                values = xlit.alternatives(VARIANTS.get(word, word), lang, reverse)
                beam_cache[key] = [
                    unicodedata.normalize("NFC", v).casefold() for v in values[:8]
                ]
            except Exception:
                beam_cache[key] = []
        return beam_cache[key]

    for i, row in enumerate(table):
        left = prepared[0][i]
        for j, k in enumerate(row):
            if k != "unresolved":
                continue
            right = prepared[1][j]
            sa, sb = left[1], right[1]
            if "Latin" not in (sa, sb) or sa == sb:
                continue
            latin, native = (left, right) if sa == "Latin" else (right, left)
            word, _, forward = latin[:3]
            original, script, back, reading, _, _, neg, _ = native
            if (
                script != "Devanagari"
                or not forward
                or not back
                or neg
                or latin[6]
                or word in NEG
                or original in NEG
                or re.search(r"\d", word)
                or re.search(r"\d", original)
                or word in CURRENCY
                or original in CURRENCY
            ):
                continue
            eforms = english_loan_forms(word)
            ikey = indic_loan_key(original) if eforms else None
            # 1. Multi-syllable loanword phonetic cycle where both native target and forward
            #    model proposal belong to the Latin token's derived English phonetic forms.
            if (
                len(word) >= 7
                and eforms
                and ikey in eforms
                and indic_loan_key(forward) in eforms
            ):
                row[j] = "loan_phonetic"
                continue
            # 2. English loanword phonetic match corroborated by model beam(s).
            if eforms and ikey in eforms:
                rev = beam(original, True)
                if rev is not None and word in rev:
                    if forward == original:
                        row[j] = "loan_phonetic"
                        continue
                    fwd = beam(word, False)
                    if fwd is not None and original in fwd:
                        row[j] = "loan_phonetic"
                        continue
            # 3. Nukta-only variant for longer words corroborated by reverse beam.
            if (
                len(word) >= 5
                and fold_nukta(forward) == fold_nukta(original)
                and forward != original
            ):
                rev = beam(original, True)
                if rev is not None and word in rev:
                    row[j] = "orthographic"
                    continue
            # 3b. Marathi zh/jh orthographic variant for Devanagari झ (e.g. mazhya/माझ्या).
            if (
                lang == "mr"
                and len(word) >= 5
                and forward == original
                and "झ" in original
                and back.replace("jh", "zh") == word.replace("jh", "zh")
            ):
                row[j] = "orthographic"
                continue
            # 4. Long-word nasal/high-vowel variant (no internal aa->a) with mutual beam.
            if (
                len(word) >= 6
                and indic_uv_key(back) == indic_uv_key(word)
                and indic_uv_key(reading) == indic_uv_key(word)
            ):
                fwd = beam(word, False)
                rev = beam(original, True)
                if (
                    fwd is not None
                    and rev is not None
                    and original in fwd
                    and word in rev
                ):
                    row[j] = "orthographic"
    return beam_cache


def evaluate(a, b, spans, lang="unknown", model_ready=False):
    left, right = tokens(a, spans[0]), tokens(b, spans[1])
    x, y = [t[0] for t in left], [t[0] for t in right]
    if not x or len(x) > 600 or len(y) > 600:
        return None, None, {}
    proposals = [predictions(side) for side in spans]
    loans = [
        {
            unicodedata.normalize("NFC", t["original"]).casefold(): t["loanReading"]
            for t in side
            if t.get("loanReading")
        }
        for side in spans
    ]
    contexts = []
    for side in spans:
        ctx = {}
        for t in side:
            w = unicodedata.normalize("NFC", t["original"]).casefold()
            ctx[VARIANTS.get(w, w)] = (t.get("negator"), t.get("finalVowel"))
        contexts.append(ctx)
    prepared = [
        [projection(w, p, lmap, ctx) for w in words]
        for words, p, lmap, ctx in zip((x, y), proposals, loans, contexts)
    ]
    table = [[evidence(r, h) for h in prepared[1]] for r in prepared[0]]
    beam_cache = _corroborate_unresolved(table, prepared, lang, model_ready)
    upper, _ = align(x, y, table, {"confirmed"}, False)
    errors, path = align(x, y, table, set(SUPPORTED))
    lower, _ = align(x, y, table, {*SUPPORTED, "unresolved"}, False)
    columns, i, j = [], 0, 0
    count = dict.fromkeys(
        (*SUPPORTED, "unresolved", "different", "deleted", "inserted"), 0
    )
    protected = 0
    for r, h, k in path:
        count[k] += 1
        protected += k == "confirmed" and (r in CURRENCY or r[-1].isdigit())
        sides = []
        for word, items, n in ((r, left, i), (h, right, j)):
            projection_side = prepared[len(sides)]
            sides.append(
                None
                if word is None
                else dict(
                    canonical=word,
                    projected=projection_side[n][4],
                    loanReading=projection_side[n][5],
                    proposal=projection_side[n][2],
                    start=items[n][1],
                    end=items[n][2],
                    original=items[n][3],
                )
            )
        i, j = i + (r is not None), j + (h is not None)
        columns.append(
            dict(
                reference=sides[0],
                hypothesis=sides[1],
                result=LABEL.get(k, "review"),
                match=k,
            )
        )
    plain = [" ".join(t[4] for t in side) for side in prepared]
    roman = not any(re.search(r"[^\p{Latin}\p{Common}\p{Inherited}]", p) for p in plain)
    chars = text_score(*plain) if plain[0].strip() else None
    n = len(x)
    result = dict(
        policy=VERSION,
        scoreType="policy-based, not validated",
        method=CONTEXT,
        wer=errors / n,
        lower=lower / n,
        upper=upper / n,
        referenceWords=n,
        substitutions=count["unresolved"] + count["different"],
        deletions=count["deleted"],
        insertions=count["inserted"],
        confirmedCoverage=count["confirmed"] / n,
        uncertainCoverage=(sum(count[k] for k in SUPPORTED[1:])) / n,
        protectedMatches=protected,
        romanizedCer=chars["cer"] if roman and chars else None,
        projectedCer=chars["cer"] if chars else None,
        projection="Roman" if roman else "mixed script",
        errors=errors,
        characterErrors=round(chars["cer"] * len(plain[0])) if chars else None,
        unresolvedWords=count["unresolved"],
        evidence=count,
        romanizedCharacters=len(plain[0]),
    )
    return result, columns, beam_cache


def review_columns(columns, diagnostic, beam_cache=None):
    """Annotate the fixed path only. Never use candidate ranks as edit costs."""
    lang = diagnostic["language"].split("-")[0]
    sources = [
        {(t["start"], t["end"]): t for t in side} for side in diagnostic["spans"]
    ]
    preloaded = beam_cache or {}
    cache = {}
    unresolved_keys = set()

    def beam(token, reverse):
        word = unicodedata.normalize("NFC", token["original"]).casefold()
        key = (VARIANTS.get(word, word), reverse)
        if key not in cache:
            if key in preloaded:
                cache[key] = {"status": "ok", "candidates": list(preloaded[key][:8])}
            else:
                if len(unresolved_keys) >= 8:
                    return {"status": "budget exhausted"}
                try:
                    values = xlit.alternatives(key[0], lang, reverse)
                    cache[key] = {"status": "ok", "candidates": list(values[:8])}
                except Exception:
                    cache[key] = {"status": "unavailable"}
            unresolved_keys.add(key)
        return cache[key]

    # Pre-seed unresolved budget with preloaded keys belonging to actually unresolved columns
    # so resolved loanwords do not starve diagnostics on genuinely unresolved tokens, while
    # preserving the strict 8-lookup cap when columns remain unresolved.
    for col in columns:
        if col["match"] == "unresolved":
            for side, idx in ((col["reference"], 0), (col["hypothesis"], 1)):
                if side:
                    t = sources[idx].get((side["start"], side["end"]))
                    if t:
                        w = unicodedata.normalize("NFC", t["original"]).casefold()
                        key = (VARIANTS.get(w, w), t["script"] != "Latin")
                        if key in preloaded:
                            unresolved_keys.add(key)

    def direction(token, reverse, target):
        result = beam(token, reverse)
        candidates = result.get("candidates", [])
        folded = [unicodedata.normalize("NFC", w).casefold() for w in candidates]
        return dict(result, rank=folded.index(target) + 1 if target in folded else None)

    region = 0
    for i, col in enumerate(columns):
        # Expose single-sided language cues on alignment columns.
        for name, idx in (("reference", 0), ("hypothesis", 1)):
            if col[name]:
                src = sources[idx].get((col[name]["start"], col[name]["end"]))
                if src and src.get("tokenLang"):
                    col[name]["tokenLang"] = src["tokenLang"]
        if col["match"] in SUPPORTED:
            # The historical reading comparison lowercases retroflex markers.
            if col["match"] == "reading" and any(
                sound(col[k]["canonical"]) != sound(col[k]["canonical"]).lower()
                for k in ("reference", "hypothesis")
            ):
                col["readingWarning"] = "Roman reading loses consonant distinctions"
            elif col["match"] == "loan_phonetic":
                col["loanWarning"] = (
                    "English loanword phonetic match; verify homophones or inflection in context"
                )
            elif col["match"] == "orthographic":
                col["variantWarning"] = (
                    "Orthographic, nukta or vowel-length variant; verify spelling in context"
                )
            continue
        if not i or columns[i - 1]["match"] in SUPPORTED:
            region += 1
        col["editGroup"] = region
        if (
            col["match"] != "unresolved"
            or lang not in {"hi", "mr"}
            or not diagnostic["modelReady"]
        ):
            continue
        sides = [col["reference"], col["hypothesis"]]
        pair = [index.get((t["start"], t["end"])) for t, index in zip(sides, sources)]
        if not all(
            t and t["proposal"] and not t["identifier"] and not t["negator"]
            for t in pair
        ):
            continue
        if pair[0]["script"] != "Latin":
            pair.reverse()
            sides.reverse()
        latin, native = pair
        if (latin["method"], native["method"], native["script"]) != (
            "roman-to-native",
            "native-to-roman",
            "Devanagari",
        ):
            continue
        word, original = [t["canonical"] for t in sides]
        reading = sound(original)
        forward = direction(latin, False, original)
        reverse = direction(native, True, word)
        # Exact membership describes the decoders, never lexical equivalence.
        directions = [
            name
            for name, result in (("forward", forward), ("reverse", reverse))
            if result["rank"]
        ]
        complete = all(result["status"] == "ok" for result in (forward, reverse))
        col["reviewOnly"] = dict(
            membership=" + ".join(directions)
            or ("neither beam" if complete else "unknown"),
            complete=complete,
            competingRomanForms=sum(
                unicodedata.normalize("NFC", w).casefold() != word
                for w in reverse["candidates"]
            )
            if reverse["status"] == "ok"
            else None,
            forward=forward,
            reverse=reverse,
            reading=reading,
            spelling=[
                spelling(t) for t in (word, reading.lower(), sides[1]["proposal"] or "")
            ],
        )


def apply(diagnostic, a, b):
    """Publish counts only for the actual canonical path."""
    lang = diagnostic["language"].split("-")[0]
    result, columns, beam_cache = evaluate(
        a, b, diagnostic["spans"], lang=lang, model_ready=diagnostic["modelReady"]
    )
    if result is None:
        diagnostic["reasons"].append("Empty or oversized canonical alignment")
        return
    counts = result["evidence"]
    literal = counts["confirmed"]
    unresolved = counts["unresolved"]
    diagnostic.update(
        score=result,
        columns=columns,
        total=len(columns),
        literal=literal,
        comparable=len(columns) - unresolved,
        unresolved=unresolved,
        proposed=sum(counts[k] for k in SUPPORTED[1:]),
        differences=counts["different"],
        insertions=counts["inserted"],
        deletions=counts["deleted"],
        coverage="literal"
        if literal == len(columns)
        else "unresolved"
        if unresolved == len(columns)
        else "partial",
    )
    review_columns(columns, diagnostic, beam_cache)
