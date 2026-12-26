from .metrics import score, spans


def test_switch():
    assert spans(score("आज project आहे", "आज plan आहे"), "mr en mr")["affected"] == 2
