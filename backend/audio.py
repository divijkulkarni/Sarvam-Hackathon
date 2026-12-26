import io
import subprocess

import imageio_ffmpeg
import numpy as np
import soundfile as sf


def convert(data, *args):
    p = subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-protocol_whitelist",
            "pipe",
            "-format_whitelist",
            "wav,flac,mp3,ogg,matroska,webm,mov,mp4,m4a,3gp,3g2,mj2,aac",
            "-i",
            "pipe:0",
            "-t",
            "31",
            "-ac",
            "1",
            "-ar",
            "16000",
            *args,
            "-f",
            "f32le",
            "pipe:1",
        ],
        input=data,
        capture_output=True,
        timeout=12,
    )
    if p.returncode:
        raise ValueError("Cannot decode audio. Try PCM WAV.")
    return np.frombuffer(p.stdout, dtype="<f4")


def wav(x):
    b = io.BytesIO()
    sf.write(b, x, 16000, format="WAV", subtype="PCM_16")
    return b.getvalue()


def rms(x):
    return float(np.sqrt(np.mean(x * x)))


def inspect(data):
    if not data or len(data) > 12000000:
        raise ValueError("Choose audio up to 12 MB.")
    x = convert(data, "-af", "aresample=ochl=mono:rematrix_maxval=1")
    if len(x) > 480000:
        raise ValueError("Over 30 seconds. Select a shorter clip before upload.")
    if len(x) < 1600 or not np.isfinite(x).all() or abs(x).max() > 10:
        raise ValueError("Invalid or very short recording.")
    frames = x[: len(x) // 320 * 320].reshape(-1, 320)
    levels = np.sqrt(np.mean(frames**2, axis=1))
    meta = {}
    try:
        info = sf.info(io.BytesIO(data))
        meta = dict(rate=info.samplerate, channels=info.channels, format=info.subtype)
    except sf.LibsndfileError:
        pass
    issues = []
    silence = float(np.mean(levels < 0.003))
    clip = float(np.mean(abs(x) >= 0.999))
    if silence > 0.8:
        issues.append("Mostly silent. Check the microphone.")
    if clip > 0.005:
        issues.append("Clipping detected. Reduce input gain.")
    if rms(x) < 0.01:
        issues.append("Low level. Move closer to the mic.")
    return x, dict(
        **meta,
        seconds=len(x) / 16000,
        size=len(data),
        peak=float(abs(x).max()),
        rms=rms(x),
        silence=silence,
        clip=clip,
        dc=float(x.mean()),
        issues=issues,
    )


def variation(x, label, seed, noise):
    if label == "Clean":
        return x
    if label.endswith("x"):
        return convert(wav(x), "-af", "atempo=" + label[:-1])
    if label == "Telephone":
        return convert(wav(x), "-af", "highpass=f=300,lowpass=f=3400")
    if label == "Quiet":
        return x * 0.2
    if label == "Clipped":
        return np.clip(x * 4, -0.99, 0.99)
    if rms(x) < 1e-6:
        raise ValueError("Silent input cannot define SNR.")
    n = np.random.default_rng(seed).standard_normal(len(x))
    if noise == "Pink":
        n = np.fft.irfft(
            np.fft.rfft(n) / np.sqrt(np.maximum(1, np.arange(len(n) // 2 + 1))), len(x)
        )
        n -= n.mean()
    y = x + n * rms(x) / rms(n) * 10 ** (-float(label.split()[0]) / 20)
    return y / max(1, abs(y).max() / 0.98)
