import numpy as np
import pytest

from .audio import inspect, rms, variation, wav


def test_audio():
    x = np.sin(np.arange(16000) * 0.1) * 0.05
    assert inspect(wav(x))[1]["seconds"] == 1
    y = variation(x, "10 dB", 42, "White")
    assert np.array_equal(y, variation(x, "10 dB", 42, "White"))
    assert 20 * np.log10(rms(x) / rms(y - x)) == pytest.approx(10)
    assert abs(variation(x * 18, "0 dB", 1, "Pink")).max() <= 0.981
    assert len(variation(x, "1.25x", 1, "Pink")) < len(x)
    with pytest.raises(ValueError):
        inspect(b"bad")
    with pytest.raises(ValueError):
        inspect(wav(np.zeros(500000)))
