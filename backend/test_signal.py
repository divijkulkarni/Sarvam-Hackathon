import io
import subprocess

import imageio_ffmpeg
import numpy as np
import pytest
import soundfile as sf

from .audio import inspect, variation, wav


def signal(rate=16000):
    return 0.08 * np.sin(2 * np.pi * 220 * np.arange(2 * rate) / rate)


@pytest.mark.parametrize("rate", [8000, 16000, 44100, 48000])
@pytest.mark.parametrize("channels", [1, 2])
def test_pcm(rate, channels):
    b = io.BytesIO()
    x = signal(rate)
    sf.write(b, x if channels == 1 else np.column_stack([x, x]), rate, format="WAV")
    y, m = inspect(b.getvalue())
    assert len(y) == 32000 and (m["rate"], m["channels"], m["format"]) == (
        rate,
        channels,
        "PCM_16",
    )
    assert m["rms"] == pytest.approx(0.08 / np.sqrt(2), abs=0.0001)
    assert m["peak"] == pytest.approx(0.08, abs=0.001)


@pytest.mark.parametrize("fmt", ["wav", "mp3", "flac", "ogg", "webm", "m4a"])
def test_codec(fmt, tmp_path):
    p = tmp_path / ("clip." + fmt)
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-i",
            "pipe:0",
            "-vn",
            str(p),
        ],
        input=wav(signal()),
        check=True,
    )
    y, m = inspect(p.read_bytes())
    assert abs(m["seconds"] - 2) < 0.15 and 0.04 < m["rms"] < 0.08


@pytest.mark.parametrize("noise", ["Pink", "White"])
@pytest.mark.parametrize("target", [30, 20, 15, 10, 5, 0])
def test_snr(noise, target):
    x = signal()

    def f(a, n):
        return variation(a, str(target) + " dB", n, noise)

    y = f(x, 42)
    assert np.array_equal(y, f(x, 42)) and not np.array_equal(y, f(x, 43))

    def db(s, n):
        return 10 * np.log10(np.sum(s * s) / np.sum(n * n))

    assert db(x, y - x) == pytest.approx(target, abs=0.1)
    z = f(x * 12, 42)
    gain = 0.98 / np.max(abs(y))
    assert np.max(abs(z)) <= 0.981
    assert db(x * gain, z - x * gain) == pytest.approx(target, abs=0.1)
    assert np.allclose(z, gain * y)
    with pytest.raises(ValueError):
        f(np.zeros(2000), 42)


@pytest.mark.parametrize("speed", [0.75, 0.9, 1, 1.1, 1.25, 1.5])
def test_speed(speed):
    x = signal()
    y = variation(x, "Clean" if speed == 1 else str(speed) + "x", 42, "Pink")
    assert len(y) == pytest.approx(len(x) / speed, rel=0.025)
    assert np.argmax(abs(np.fft.rfft(y))) * 16000 / len(y) == pytest.approx(220, abs=3)


def test_levels():
    x = signal()
    assert np.array_equal(variation(x, "Clean", 0, "Pink"), x)
    assert np.allclose(variation(x, "Quiet", 0, "Pink"), x * 0.2)
    assert max(abs(variation(x * 10, "Clipped", 0, "Pink"))) == 0.99
    assert len(variation(x, "Telephone", 0, "Pink")) == len(x)
    assert inspect(wav(x * 0))[1]["silence"] == 1
    assert inspect(wav(x * 0.01))[1]["issues"]
    assert inspect(wav(x * 20))[1]["clip"] > 0.1
    for data in [b"", b"not audio", wav(x[:100]), b"0" * 12000001]:
        with pytest.raises(ValueError):
            inspect(data)
