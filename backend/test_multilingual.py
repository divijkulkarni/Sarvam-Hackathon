import pytest

from .metrics import score
from .multilingual import analyze, canonical

GOLDEN = [
    (
        "I want to book a train ticket from Pune to Mumbai tomorrow morning.",
        "I want to book a train ticket from Pune to Mumbai tomorrow morning.",
    ),
    ("मेरा बजट तीन हजार पाँच सौ रुपये है।", "मेरा बजट 3500 रुपये है।"),
    ("माझे बजेट दोन हजार रुपये आहे.", "माझे बजेट ₹2000 आहे."),
    ("मेरा बजट तीन हजार पाँच सौ रुपये है।", "मेरा बजट 5300 रुपये है।"),
    (
        "kal morning mujhe pune se mumbai ki ticket book karni hai budget fifteen hundred rupees hai aur return ticket cancel mat karna",
        "कल मॉर्निंग मुझे पुणे से मुंबई की टिकट बुक करनी है बजट 1500 रुपये है और रिटर्न टिकट कैंसल मत करना",
    ),
    ("रिटर्न टिकट कैंसल मत करना।", "रिटर्न टिकट कैंसल करना।"),
    ("परतीचे तिकीट रद्द करू नका.", "परतीचे तिकीट रद्द करा."),
    ("मुझे पुणे से मुंबई जाना है।", "मुझे पुणे से दिल्ली जाना है।"),
    ("Pay 3500 rupees.", "Pay 3500 dollars."),
    (
        "Do not cancel the ticket, but book the hotel.",
        "Cancel the ticket, but do not book the hotel.",
    ),
]


@pytest.mark.parametrize("i", range(10))
def test_golden(i):
    a, b = GOLDEN[i]
    d = analyze(a, b)
    assert d["available"] == (i != 4)
    assert d["scriptMismatch"] == (i == 4)
    assert (score(d["enhancedRef"], d["enhancedText"])["wer"] == 0) == (i in [0, 1, 2])
    if i in [0, 1, 2, 4]:
        assert not d["risks"]
    if i in [3, 5, 6, 8, 9]:
        assert d["risks"]
    if i in [3, 8]:
        assert d["risks"][0]["status"] == "confirmed"
    if i:
        assert score(a, b)["errors"] > 0


@pytest.mark.parametrize(
    "text,value",
    [
        ("fifteen hundred", 1500),
        ("one thousand five hundred", 1500),
        ("three thousand five hundred", 3500),
        ("पंद्रह सौ", 1500),
        ("पन्द्रह सौ", 1500),
        ("एक हजार पाँच सौ", 1500),
        ("तीन हज़ार पांच सौ", 3500),
        ("तीन हजार पाचशे", 3500),
        ("पंधराशे", 1500),
        ("teen hazaar paanch sau", 3500),
        ("३५००", 3500),
        ("२,०००", 2000),
        ("दो लाख", 200000),
        ("two crore", 20000000),
        ("दोन कोटी", 20000000),
        ("१,५०,०००", 150000),
    ],
)
def test_number(text, value):
    assert canonical(text)[0] == [str(value)]
    assert canonical(str(value))[0] == [str(value)]


@pytest.mark.parametrize(
    "text",
    [
        "₹2,000",
        "INR 2000",
        "Rs. 2000",
        "2000 रुपये",
        "दोन हजार रुपये",
        "दो हजार रुपये",
        "two thousand rupees",
    ],
)
def test_money(text):
    d = analyze(text, "₹2000", "two thousand rupees")
    assert not d["risks"] and d["enhancedRef"] == d["enhancedText"]


@pytest.mark.parametrize(
    "a,b",
    [
        ("₹3500", "₹350"),
        ("₹3500", "₹3500.50"),
        ("₹2000", "₹200"),
        ("₹2000", "₹-2000"),
        ("3500 रुपये", "रुपये"),
        ("₹500", "₹500 और ₹500"),
        ("Pay ₹500 to A and ₹1000 to B", "Pay ₹1000 to A and ₹500 to B"),
        ("पैसे भेजना मत", "पैसे भेजना"),
        ("करू नये", "करू"),
        ("do not send", "send"),
        ("don't book", "book"),
        ("allow", "deny"),
        ("cancel mat karna", "cancel karna"),
        ("नाही", "हो"),
        ("nako", ""),
        ("never delete", "delete"),
    ],
)
def test_changes(a, b):
    d = analyze(a, b)
    assert d["risks"] and d["enhancedRef"] != d["enhancedText"]


@pytest.mark.parametrize(
    "a,b",
    [
        ("कल", "आज"),
        ("पुणे", "मुंबई"),
        ("मंगलवार", "सोमवार"),
        ("१२", "12"),
        ("。", "."),
        ("東京", "東京"),
        ("notable", "notable"),
        ("natal", "natal"),
        ("नही", "नहीं"),
    ],
)
def test_scripts(a, b):
    d = analyze(a, b)
    assert not d["scriptMismatch"] and not d["risks"]
    if a in ["कल", "पुणे", "मंगलवार"]:
        assert d["enhancedRef"] != d["enhancedText"]


def test_uncertainty():
    for a, b in [
        ("राम", "ram"),
        ("xyz", "कल"),
        ("1,23", "123"),
        ("one two three", "123"),
    ]:
        assert not analyze(a, b)["available"]
    assert not analyze("cancel mat karna", "कैंसल मत करना")["risks"]
    assert analyze("ना", "")["risks"][0]["status"] == "review"
    assert analyze("kal पुणे", "कल पुणे")["scriptMismatch"]


@pytest.mark.parametrize(
    "a,b",
    [
        ("ID 00123", "123"),
        ("1,00", "100"),
        ("3.5", "35"),
        ("₹-200", "₹200"),
        ("₹500 ₹500", "₹500"),
        ("15 January", "15 February"),
        ("Pune", "Mumbai"),
    ],
)
def test_preserve_differences(a, b):
    d = analyze(a, b, "Pune")
    assert d["risks"] and d["enhancedRef"] != d["enhancedText"]


def test_long_input():
    d = analyze("कल " * 1000, "kal " * 1250)
    assert d["scriptMismatch"] and len(d["enhancedText"].split()) == 1250


INR_CASES = [
    ("₹1500", "1500"),
    ("₹ 1500", "1500"),
    ("₹1,500", "1500"),
    ("₹ 1,500", "1500"),
    ("INR 1500", "1500"),
    ("INR 1,500", "1500"),
    ("1500 INR", "1500"),
    ("Rs. 1500", "1500"),
    ("Rs 1500", "1500"),
    ("1500 rupees", "1500"),
    ("1,500 rupees", "1500"),
    ("fifteen hundred rupees", "1500"),
    ("one thousand five hundred rupees", "1500"),
    ("1500 रुपये", "1500"),
    ("1500 रुपए", "1500"),
    ("१५०० रुपये", "1500"),
    ("₹१५००", "1500"),
    ("पंद्रह सौ रुपये", "1500"),
    ("पन्द्रह सौ रुपये", "1500"),
    ("पंधराशे रुपये", "1500"),
    ("pandrah sau rupaye", "1500"),
    ("pandrah sau rupees", "1500"),
    ("₹2000", "2000"),
    ("₹2,000", "2000"),
    ("INR 2000", "2000"),
    ("2000 rupees", "2000"),
    ("two thousand rupees", "2000"),
    ("दो हजार रुपये", "2000"),
    ("दोन हजार रुपये", "2000"),
    ("२००० रुपये", "2000"),
    ("2000 रुपये", "2000"),
    ("₹3500", "3500"),
    ("₹3,500", "3500"),
    ("INR 3500", "3500"),
    ("3500 rupees", "3500"),
    ("three thousand five hundred rupees", "3500"),
    ("तीन हजार पाँच सौ रुपये", "3500"),
    ("तीन हजार पांच सौ रुपये", "3500"),
    ("तीन हज़ार पाँच सौ रुपये", "3500"),
    ("तीन हजार पाचशे रुपये", "3500"),
    ("३५०० रुपये", "3500"),
    ("teen hazaar paanch sau rupees", "3500"),
    ("₹1500.0", "1500"),
    ("₹1500.00", "1500"),
    ("₹1500 रुपये", "1500"),
    ("Rs.\xa0१५००", "1500"),
    ("1500 रूपया", "1500"),
    ("1500 रूपए", "1500"),
    ("1500 रुप\u200dये", "1500"),
    ("iNr 1500", "1500"),
    ("1500 रुपयें", "1500"),
]


@pytest.mark.parametrize("expression,amount", INR_CASES)
def test_inr_forms(expression, amount):
    expected = "inr " + amount
    for ref, hyp in [(expression, expected), (expected, expression)]:
        result = analyze(ref, hyp)
        assert result == analyze(ref, hyp)
        assert result["available"] and not result["risks"]
        assert result["enhancedRef"] == result["enhancedText"] == expected
        for entities in result["entities"]:
            assert len(entities) == 1
            assert entities[0]["currency"] == "inr" and entities[0]["amount"] == amount
            assert canonical(entities[0]["canonical"])[1] == [("inr", amount)]


@pytest.mark.parametrize("suffix", ["रुपये", "रूपया", "रुप\u200dये", "रुप\u200cये", "रूपए"])
def test_inr_sentence(suffix):
    a = "Kal morning mujhe Pune se Mumbai ki ticket book karni hai, budget fifteen hundred rupees hai, aur return ticket cancel mat karna."
    b = f"कल मॉर्निंग मुझे पुणे से मुंबई की टिकट बुक करनी है, बजट 1500 {suffix} है, और रिटर्न टिकट कैंसल मत करना।"
    for x, y in [(a, b), (b, a)]:
        d = analyze(x, y)
        assert d["scriptMismatch"] and not d["available"] and not d["risks"]
        assert d["diagnostic"]["unresolved"] > 0
        assert [side[0]["canonical"] for side in d["entities"]] == ["inr 1500"] * 2
        m = score(d["enhancedRef"], d["enhancedText"])
        assert m["words"] == m["output"] == len(m["alignment"]) == 21
        assert m["errors"] == 19 and m["correct"] == 2


@pytest.mark.parametrize(
    "other",
    [
        "₹15000",
        "₹150",
        "₹1501",
        "₹1500.50",
        "₹1500.01",
        "-₹1500",
        "$1500",
        "1500 dollars",
        "1500 tickets",
        "rupees",
        "₹1500 and ₹500",
        "₹1500 and ₹1500",
        "account ID 001500",
    ],
)
def test_inr_differences(other):
    d = analyze("₹1500", other)
    assert d["risks"] and d["enhancedRef"] != d["enhancedText"]
    if other == "-₹1500":
        assert d["entities"][1][0]["amount"] == "-1500"
        assert d["risks"][0]["status"] == "confirmed"


def test_inr_precision_and_boundaries():
    assert canonical("₹1500.0100")[1] == [("inr", "1500.01")]
    assert canonical("₹1.0000000000000000001")[1] != canonical("₹1")[1]
    assert canonical("₹500 ₹1000")[1] == [("inr", "500"), ("inr", "1000")]
    assert canonical("₹500 ₹500")[1] == [("inr", "500")] * 2
    assert canonical("1500.00")[1] == [(None, "1500.00")]
    assert canonical("001500")[1] == [(None, "001500")]
    assert canonical("1500 रुपयXYZ")[1] == [(None, "1500")]
    assert analyze("₹1500", "₹1500 dollars")["available"] is False
    assert (
        analyze("₹1500 cancel mat karna", "1500 रुपये कैंसल करना")["risks"][0]["kind"]
        == "negation"
    )

    assert len(analyze("₹1500", "1500 tickets")["risks"]) == 1
    assert canonical("₹1500 rupees do not cancel")[0] == [
        "inr",
        "1500",
        "do",
        "not",
        "cancel",
    ]
    assert canonical("₹500 ₹1000")[0] == canonical("inr 500 inr 1000")[0]


@pytest.mark.parametrize("alias", "रुपीस रूपीस रुपीज़ रूपीज़ रुपीज रूपीज रुपी रूपी".split())
def test_devanagari_rupee_marker(alias):
    assert canonical(f"२,७५० {alias}")[:2] == (["inr", "2750"], [("inr", "2750")])
    assert canonical(f"42.75 {alias}")[:2] == canonical("42.75 rupees")[:2]
    assert canonical(alias)[1] == []
    for word in (f"सु{alias}", f"{alias}दार"):
        assert canonical(f"1500 {word}")[1] == [(None, "1500")]


@pytest.mark.parametrize(
    "other",
    [
        "15000 रुपीस",
        "150 रुपीस",
        "1500 dollars",
        "1500 tickets",
        "1500.50 रुपीस",
        "-1500 रुपीस",
        "रुपीस",
        "1500 रुपीस और 500 रुपीस",
        "1500",
    ],
)
def test_rupee_amount_differences(other):
    d = analyze("1500 रुपीस", other)
    assert d["enhancedRef"] != d["enhancedText"]
    assert d["risks"]


def test_rupee_negation_and_bare_number():
    signed = analyze("1500 रुपीस", "negative 1500 रुपीस")
    assert signed["enhancedRef"] != signed["enhancedText"]
    assert canonical("1500")[1] == [(None, "1500")]
    d = analyze("1500 रुपीस कैंसिल मत करना", "1500 रुपीस कैंसिल करना")
    assert d["enhancedRef"] != d["enhancedText"]
    assert d["risks"]


@pytest.mark.parametrize("negative", ["", "मत "])
def test_cancel_nasal_spelling_keeps_command_polarity(negative):
    from . import hybrid_fields, main

    a = f"कल सुबह नौ बजे मेरी मीटिंग है, उसे कैंसल {negative}करना।"
    b = f"कल सुबह 9 बजे मेरी मीटिंग है, उसे कैन्सल {negative}करना।"
    for ref, text in ((a, b), (b, a)):
        row = {}
        main.enrich(row, ref, text, "", "hi-IN", "hi-IN")
        assert not row["risks"]
        fields = hybrid_fields.compare(ref, text, "hi-IN")
        assert fields["reference"]["scope"] == fields["hypothesis"]["scope"]
        assert fields["reference"]["scope"][0][0] == "cancel"
        assert not fields["flags"]
    assert score("कैंसल", "कैन्सल")["wer"] == 1
    assert score("कैंसल", "कैन्सल")["cer"] > 0


@pytest.mark.parametrize(
    "text, expected",
    [
        ("कैन्सल करना", "negation"),
        ("कैन्सल नहीं करना", "negation"),
        ("बुक मत करना", "command or scope"),
        ("मत करना", "command or scope"),
    ],
)
def test_cancel_spelling_preserves_real_warnings(text, expected):
    from . import main

    for a, b in (("कैन्सल मत करना", text), (text, "कैन्सल मत करना")):
        row = {}
        main.enrich(row, a, b, "", "hi-IN", "hi-IN")
        assert expected in {risk["kind"] for risk in row["risks"]}
        assert row["contextReview"]["protectedConflict"]
        assert row["contextReview"]["wer"] is None
