"""Independent field extraction for assisted review. No V9 score inputs."""

import unicodedata as ud
from decimal import Decimal, localcontext

import regex as re

from .context import fields
from .multilingual import COMMANDS, CURRENCY, SCALE, VALUES, VARIANTS, groups

# Cardinal spellings checked against Unicode CLDR hi/mr RBNF, see docs.
HI = "शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पन्द्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरेसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानबे बानबे तिरानबे चौरानबे पंचानबे छियानबे सत्तानबे अट्ठानबे निन्यानबे".split()
MR = "शून्य एक दोन तीन चार पाच सहा सात आठ नऊ दहा अकरा बारा तेरा चौदा पंधरा सोळा सतरा अठरा एकोणीस वीस एकवीस बावीस तेवीस चोवीस पंचवीस सव्वीस सत्तावीस अठ्ठावीस एकोणतीस तीस एकतीस बत्तीस तेहतीस चौतीस पस्तीस छत्तीस सदतीस अडतीस एकोणचाळीस चाळीस एक्केचाळीस बेचाळीस त्रेचाळीस चव्वेचाळीस पंचेचाळीस सेहेचाळीस सत्तेचाळीस अठ्ठेचाळीस एकोणपन्नास पन्नास एक्कावन्न बावन्न त्रेपन्न चौपन्न पंचावन्न छप्पन्न सत्तावन्न अठ्ठावन्न एकोणसाठ साठ एकसष्ट बासष्ट त्रेसष्ट चौसष्ट पासष्ट सहासष्ट सदुसष्ट अडुसष्ट एकोणसत्तर सत्तर एकाहत्तर बाहत्तर त्र्याहत्तर चौर्‍याहत्तर पंच्याहत्तर शहात्तर सत्त्याहत्तर अठ्ठ्याहत्तर एकोणऐंशी ऐंशी एक्क्याऐंशी ब्याऐंशी त्र्याऐंशी चौर्‍याऐंशी पंच्याऐंशी शहाऐंशी सत्त्याऐंशी अठ्ठ्याऐंशी एकोणनव्वद नव्वद एक्याण्णव ब्याण्णव त्र्याण्णव चौर्‍याण्णव पंच्याण्णव शहाण्णव सत्त्याण्णव अठ्ठ्याण्णव नव्व्याण्णव".split()
NUM = {
    **VALUES,
    **{w: i for table in (HI, MR) for i, w in enumerate(table)},
    **groups(
        {
            0: "shunya",
            2: "don",
            3: "tin teen",
            4: "char chaar",
            5: "पांच paach",
            6: "छः छे chhe chhah saha sahaa",
            7: "saat",
            8: "aath",
            9: "nau",
            10: "das daha dahaa",
            11: "gyarah gyaarah akara akraa akra",
            12: "barah bara baaraa",
            13: "terah",
            14: "chaudah",
            16: "solah",
            17: "satrah",
            18: "atharah",
            19: "unnis",
            20: "bees vees",
            21: "ikkis",
            25: "pachis",
            30: "tees",
            40: "chalis",
            44: "चवालीस",
            50: "pachas pannas",
            53: "तिरपन",
            60: "saath",
            63: "तिरसठ",
            70: "sattar",
            80: "assi",
            90: "nabbe",
            91: "इक्यानवे",
            92: "बानवे",
            93: "तिरानवे",
            94: "चौरानवे",
            95: "पचानवे",
            96: "छियानवे",
            97: "सत्तानवे",
            98: "अट्ठानवे",
            99: "निन्यानवे",
            100: "एकशे",
            200: "दोनशे",
            300: "तीनशे",
            400: "चारशे",
            600: "सहाशे",
            700: "सातशे",
            800: "आठशे",
            900: "नऊशे",
        }
    ),
}
SCALES = {
    **SCALE,
    "laakh": 100000,
    "करोड": 10000000,
    "करोड़": 10000000,
    "करोड़": 10000000,
    "हज़ार": 1000,
    "koti": 10000000,
    "karor": 10000000,
    "shambhar": 100,
    "शे": 100,
}
UNITS = {
    **CURRENCY,
    **groups(
        {
            "inr": "रुपये रुपए रूपये रूपए रु rs rupay rupya rupaye rupaiye",
            "paise": "paise paisa पैसे पैसा पैशे",
            "mg": "mg milligram milligrams मिलीग्राम मिलिग्राम",
            "kg": "kg kilo kilogram kilograms किलो किलोग्राम",
            "g": "g gram grams ग्राम ग्रॅम",
            "ml": "ml milliliter milliliters millilitres मिलीलीटर",
            "l": "l litar liter litre liters litres लीटर लिटर",
            "km": "km kilometers kilometres किलोमीटर",
            "cm": "cm centimeters centimetres",
            "min": "min minute minutes मिनट मिनिट मिनिटं minat minit minita",
            "day": "day days din दिन दिवस divas",
            "repetitions": "times बार baar वेळा vela velaa",
            "mm": "mm millimeters millimetres",
            "m": "m meters metres",
            "%": "% percent प्रतिशत टक्के",
        }
    ),
}
SI = set(
    "mW MW kW W mV MV V mA MA A ML Ml Mg µg μg ng ug nW µW μW nV µV μV nA µA μA".split()
)
POINT = set("point दशमलव दशांश पॉइंट dot".split())
SIGN = groups({"-": "minus negative ऋण - −", "+": "plus positive +"})
AMB = set("do दो teen tin तीन char chaar चार aath आठ saath तेरा bara".split())
NEG = groups(
    {
        "declarative": "नहीं नही नाहि नाही nahi nahin nahee naahi naahee nahii nahī not no cannot can't never without",
        "prohibitive": "मत mat नका naka nakaa नको nako नये don't",
        "particle": "न ना na naa",
    }
)
DAYS = groups(
    {
        "mon": "monday मंडे सोमवार सोमवारी somvar somvaar somwar somwaar",
        "tue": "tuesday ट्यूजडे ट्यूसडे ट्यूज़डे मंगलवार मंगळवार मंगळवारी mangalvar mangalvaar mangalwar",
        "wed": "wednesday वेडनेसडे वेन्सडे बुधवार बुधवारी budhvar budhvaar budhwar",
        "thu": "thursday थर्सडे गुरुवार गुरुवारी गुरूवार guruvar guruvaar guruwar",
        "fri": "friday फ्राइडे शुक्रवार शुक्रवारी shukravar shukravaar shukrawar",
        "sat": "saturday सैटरडे शनिवार शनिवारी shanivar shanivaar shaniwar",
        "sun": "sunday संडे रविवार रविवारी ravivar ravivaar raviwar",
        "today": "today आज aaj aj",
        "tomorrow": "tomorrow उद्या udya",
        "yesterday": "yesterday",
        "kal?": "kal कल",
        "two-days?": "परसों parson parso परवा parva parvaa",
    }
)
DAYS.update(
    {
        w + "i": v
        for w, v in DAYS.copy().items()
        if w.endswith(("var", "vaar", "war", "वार")) and w.isascii()
    }
)
MONTH = groups(
    {
        i: w
        for i, w in enumerate(
            [
                "january janvari janavari जानेवारी जनवरी",
                "february farvari faravari februvari फरवरी फ़रवरी फेब्रुवारी",
                "march मार्च",
                "april अप्रैल एप्रिल",
                "may मई मे",
                "june जून",
                "july जुलाई जुलै",
                "august अगस्त ऑगस्ट",
                "september सितंबर सितम्बर सप्टेंबर",
                "october अक्टूबर ऑक्टोबर",
                "november नवंबर नवम्बर नोव्हेंबर",
                "december दिसंबर दिसम्बर डिसेंबर",
            ],
            1,
        )
    }
)
TOKEN = re.compile(
    r"\d+(?:,\d+)+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+|[\p{L}\p{M}\u200d]+(?:'[\p{L}]+)?|[^\s]"
)
TENS = set("twenty thirty forty fifty sixty seventy eighty ninety".split())


def integer(words):
    """Descending Indian scale groups. Reject adjacent cardinals and repeated scales."""
    total = 0
    group = None
    part = None
    ceiling = 10**12
    for i, w in enumerate(words):
        if w in SCALES:
            scale = SCALES[w]
            if scale == 100:
                if group is not None or (part is None and i) or part == 0:
                    return None
                group = (part or 1) * 100
            else:
                if scale >= ceiling or (part is None and group is None and i):
                    return None
                factor = (group or 0) + (part or 0)
                if not factor and part == 0:
                    return None
                total += (factor or 1) * scale
                ceiling = scale
                group = None
            part = None
        else:
            n = int(w) if w.isdecimal() else NUM[w]
            if part is None:
                if group is not None and n >= 100:
                    return None
                if n >= 100 and w in NUM:
                    if group is not None:
                        return None
                    group = n
                else:
                    part = n
            elif words[i - 1] in TENS and 0 < n < 10:
                part += n
            else:
                return None
    return total + (group or 0) + (part or 0)


def number(seq):
    if any(len(x) > 1000 for x in seq):
        return None
    if len(seq) == 2 and seq[1] in SCALES and re.fullmatch(r"\d*\.\d+", seq[0]):
        with localcontext() as ctx:
            ctx.prec = 1100
            return format(Decimal(seq[0]) * SCALES[seq[1]], "f")
    if len(seq) == 1 and re.fullmatch(r"\d*\.\d+", seq[0]):
        return seq[0]
    if any("." in x for x in seq):
        return None
    p = next((i for i, x in enumerate(seq) if x in POINT), len(seq))
    whole = integer(seq[:p])
    if whole is None:
        return None
    if p == len(seq):
        return str(whole)
    frac = []
    for x in seq[p + 1 :]:
        if x.isdecimal():
            frac.append(x)
        elif NUM.get(x, 10) < 10:
            frac.append(str(NUM[x]))
        else:
            return None
    return str(whole) + "." + "".join(frac) if frac else None


def quantities(text, uncertain):
    raw = TOKEN.findall(re.sub(r"(?i)\b(rs|रु)\.(?=\s*\d)", r"\1 ", text))
    words = [w.casefold() for w in raw]

    def unit(i):
        if 0 <= i < len(raw):
            return raw[i] if raw[i] in SI else UNITS.get(words[i])

    i = 0
    while i < len(words):
        start = i
        sign = SIGN.get(words[i], "")
        i += bool(sign)
        prefix = (
            unit(i)
            if i < len(words) and UNITS.get(words[i]) in CURRENCY.values()
            else None
        )
        i += bool(prefix)
        if not sign and i < len(words):
            sign = SIGN.get(words[i], "")
            i += bool(sign)
        seq = []
        while i < len(words):
            x = words[i]
            # Only join tens and units, or a scale followed by a smaller cardinal.
            if seq and i + 1 < len(words):
                following = words[i + 1]
                if (
                    x == "-"
                    and seq[-1] in TENS
                    and following.isascii()
                    and 0 < NUM.get(following, 0) < 10
                ):
                    i += 1
                    continue
                if (
                    x == "and"
                    and seq[-1] in SCALES
                    and following.isascii()
                    and 0 < NUM.get(following, 0) < 100
                ):
                    i += 1
                    continue
            if "," in x and re.fullmatch(
                r"\d{1,3}(?:,\d{2})*,\d{3}(?:\.\d+)?|\d{1,3}(?:,\d{3})+(?:\.\d+)?", x
            ):
                x = x.replace(",", "")
            if (
                x in NUM
                or x in SCALES
                or x in POINT
                or x[0].isdecimal()
                or x.startswith(".")
                and len(x) > 1
            ):
                seq.append(x)
            else:
                break
            i += 1
        if not seq:
            if prefix:
                uncertain.append(raw[start])
            i = start + 1
            continue
        suffix = unit(i)
        i += bool(suffix)
        span = " ".join(raw[start:i])
        # Ambiguous words need a unit, scale or explicit count cue.
        count_cue = start > 0 and words[start - 1] in {
            "total",
            "kul",
            "ekun",
            "कुल",
            "एकूण",
            "count",
        }
        if (
            any("," in w for w in seq)
            or (prefix and suffix and prefix != suffix)
            or (
                len(seq) == 1
                and seq[0] in AMB
                and not (prefix or suffix or sign or count_cue)
            )
        ):
            uncertain.append(span)
            continue
        value = number(seq)
        if value is None:
            uncertain.append(span)
            continue
        d = Decimal(sign + value)
        yield dict(
            span=span,
            value=str(d),
            sign=sign,
            precision=max(0, -d.as_tuple().exponent),
            unit=prefix or suffix,
        )


def money(text, uncertain):
    """Bind only explicit INR major/minor units. Never round excess precision."""
    values = list(quantities(text, uncertain))
    pending = None
    for v in values:
        if v["unit"] == "paise":
            n = Decimal(v["value"])
            if v["precision"] or abs(n) >= 100:
                uncertain.append(v["span"])
                if pending:
                    yield pending
                pending = None
                continue
            if pending:
                # Require adjacency except for an explicit conjunction.
                tokens = TOKEN.findall(text.casefold())
                joined = " ".join(tokens)
                left, right = pending["span"].casefold(), v["span"].casefold()
                if (
                    pending["precision"]
                    or v["sign"]
                    or joined.count(left) != 1
                    or not any(
                        left + sep + right in joined
                        for sep in (" ", " and ", " और ", " आणि ")
                    )
                ):
                    uncertain.append(v["span"])
                    yield pending
                    pending = None
                    continue
            with localcontext() as ctx:
                ctx.prec = 1100
                amount = (
                    Decimal(pending["value"]).copy_abs() if pending else Decimal(0)
                ) + n.copy_abs().scaleb(-2)
                sign = (pending or v)["sign"]
                if sign == "-":
                    amount = amount.copy_negate()
                yield dict(
                    value=format(amount, ".2f"),
                    unit="inr",
                    precision=2,
                    sign=sign,
                    span=((pending["span"] + " ") if pending else "") + v["span"],
                )
            pending = None
        else:
            if pending:
                yield pending
            pending = v if v["unit"] == "inr" else None
            if not pending:
                yield v
    if pending:
        yield pending


def scopes(words):
    # Compare the same ordered actions only when clause boundaries are explicit.
    clauses = [[]]
    for w in words:
        if w in {
            "but",
            "and",
            "aur",
            "lekin",
            "और",
            "लेकिन",
            "आणि",
            "पण",
            ",",
            ";",
            "।",
            ".",
        }:
            clauses.append([])
        else:
            clauses[-1].append(w)
    return [
        (COMMANDS[VARIANTS.get(w, w)], [NEG[v] for v in clause if v in NEG])
        for clause in clauses
        for w in clause
        if VARIANTS.get(w, w) in COMMANDS
    ]


def extract(text, lang):
    t = "".join(
        str(ud.decimal(c)) if c.isdecimal() else c for c in ud.normalize("NFC", text)
    )
    special = fields(t)
    identifiers = []

    def capture(m):
        code = m[1] or m[0]
        if code in special["quantity"] and not m[1]:
            return m[0]
        identifiers.append(code)
        return " "

    t = re.sub(
        r"(?i:\b(?:otp|account|pin|id|code|कोड|खाता|क्रमांक|kramaank|kramank)\b)[\s:#-]+(\d+(?:[ -]\d+)+|[A-Za-z0-9_]+(?:-[A-Za-z0-9_]+)*)(?!\w)"
        r"|(?<!\w)(?=[\w-]*\d)(?=[\w-]*\p{L})[\w-]+(?!\w)"
        r"|(?<![\w.,₹$€£])0\d{2,}(?![\w.,])",
        capture,
        t,
    )
    identifiers.extend(special["phone"])
    uncertain = []
    times = []

    def clock(m):
        h = int(m[1])
        minute = int(m[2] or "0")
        second = int(m[3] or "0")
        half = m[4]
        if (
            second >= 60
            or minute >= 60
            or (not half and h >= 24)
            or (half and not 1 <= h <= 12)
        ):
            uncertain.append(m[0])
        else:
            if half:
                h = h % 12 + 12 * (half.lower() in {"pm", "पीएम"})
            times.append(f"{h:02}:{minute:02}" + (f":{second:02}" if second else ""))
        return " "

    t = re.sub(
        r"(?i)(?<![\w:])(\d{1,2})(?::(\d\d)(?::(\d\d))?(?![\d:])|(?=\s*(?:[ap]m|एएम|पीएम)\b))(?:\s*([ap]m|एएम|पीएम)\b)?",
        clock,
        t,
    )
    words = TOKEN.findall(t.casefold())
    temporal = []
    for i, w in enumerate(words):
        if lang == "mr-IN" and w == "kaal":
            uncertain.append(w)
        elif w in DAYS or (lang == "mr-IN" and w == "काल"):
            day = DAYS.get(w, "yesterday")
            if day.endswith("?"):
                uncertain.append(w)
            temporal.append(day)
        elif w in MONTH:
            if w == "may" and not any(
                x.isdecimal() for x in words[max(0, i - 1) : i + 2]
            ):
                uncertain.append(w)
            else:
                day_num = next(
                    (
                        int(v)
                        for v in words[max(0, i - 1) : i + 2]
                        if v.isdecimal() and len(v) <= 2 and 1 <= int(v) <= 31
                    ),
                    None,
                )
                temporal.append(f"month-{MONTH[w]} day-{day_num}")
        elif w == "pm" or (w == "am" and ("AM" in text or len(words) == 1)):
            temporal.append(w)
    return dict(
        identifier=identifiers,
        negation=[NEG[w] for w in words if w in NEG],
        temporal=temporal,
        time=times,
        date=special["date"],
        scope=scopes(words),
        amounts=list(money(t, uncertain)),
        uncertain=uncertain,
    )


def compare(a, b, lang):
    x, y = [extract(t, lang) for t in (a, b)]
    flags = [
        k
        for k in ("identifier", "negation", "temporal", "date", "time")
        if x[k] != y[k]
    ]
    if (
        x["scope"] != y["scope"]
        and [p[0] for p in x["scope"]] == [p[0] for p in y["scope"]]
        and x["negation"] == y["negation"]
    ):
        flags.append("negation scope")
    ids = [z["identifier"] for z in (x, y)]
    if ids[0] == ids[1]:
        identifier_status = "same" if ids[0] else "absent"
    elif not all(ids):
        identifier_status = "missing or unparsed"
    elif [re.sub(r"[\s-]", "", s) for s in ids[0]] == [
        re.sub(r"[\s-]", "", s) for s in ids[1]
    ]:
        identifier_status = "separator difference"
    else:
        identifier_status = "mismatch"
    u, v = x["amounts"], y["amounts"]
    if [Decimal(z["value"]) for z in u] != [Decimal(z["value"]) for z in v]:
        flags.append("number")
    elif any(
        Decimal(p["value"]).is_signed() != Decimal(q["value"]).is_signed()
        for p, q in zip(u, v)
    ):
        flags.append("sign")
    if [z["unit"] for z in u if z["unit"]] != [z["unit"] for z in v if z["unit"]]:
        flags.append(
            "currency"
            if any(z["unit"] in CURRENCY.values() for z in u + v)
            else "quantity"
        )
    if (
        len(u) == len(v)
        and any(p["unit"] != q["unit"] for p, q in zip(u, v))
        and not {"quantity", "currency"}.intersection(flags)
    ):
        flags.append("association")
    # Keep ambiguity and precision visible even when numeric values coincide.
    precision_changed = len(u) == len(v) and any(
        p["precision"] != q["precision"] for p, q in zip(u, v)
    )
    orth = (
        [
            p
            for p in zip(a.split(), b.split())
            if p[0] != p[1]
            and all("फ" in w for w in p)
            and p[0].replace("फ़", "फ") == p[1].replace("फ़", "फ")
        ]
        if len(a.split()) == len(b.split())
        else []
    )
    return dict(
        reference=x,
        hypothesis=y,
        flags=flags,
        identifierStatus=identifier_status,
        canonicalEquivalent=ud.normalize("NFC", a) == ud.normalize("NFC", b),
        punctuationCandidate=not flags
        and a != b
        and re.sub(r"[।.!?]+$", "", a) == re.sub(r"[।.!?]+$", "", b),
        precisionChanged=precision_changed,
        orthographicCandidates=orth,
    )
