import pytest

from .metrics import aggregate, boundary, cost, normalize, regression, risks, rtf, score


@pytest.mark.parametrize(
    "a,b,e",
    [
        ("a", "a", 0),
        ("a", "b", 1),
        ("a a", "a", 0.5),
        ("a", "a b c", 2),
        ("a", "", 1),
        ("मुझे Pune", "मुझे मुंबई", 0.5),
        ("माझी", "माझी", 0),
        ("தமிழ்", "தமிழ்", 0),
        ("a b c", "a d c e", 2 / 3),
    ],
)
def test_score(a, b, e):
    assert score(a, b)["wer"] == e


def test_missing():
    assert score("", "a") is score("", "") is None
    assert normalize("É ५!") == normalize("e\u0301 5")
    assert score("कि", "क")["ger"] == 1
    assert len(risks("Pune mat 15", "Delhi 16", "Pune")) == 4


def test_stats():
    rows = [
        dict(label=label, normalized=score(x, "a"), latency=1)
        for label, x in [("Clean", "a"), ("5 dB", "a b c")]
    ]
    assert aggregate(rows)["micro"] == 0.5
    assert boundary(rows, 0.3) == dict(last="Clean", first="5 dB")
    assert (
        rtf(1, 2) == 0.5
        and rtf(1, 0) is None
        and cost(60, 0.49) == 0.49
        and regression(0.2, 0.3) == 10
    )
