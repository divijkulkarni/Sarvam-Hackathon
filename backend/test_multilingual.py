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
    assert d["available"]
    assert d["scriptMismatch"] == (i == 4)
    assert (score(d["enhancedRef"], d["enhancedText"])["wer"] == 0) == (
        i in [0, 1, 2, 4]
    )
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
