"""Optional local diagnostic engine. Only the explicit setup CLI uses HTTP."""

import hashlib
import os
import threading
import unicodedata as ud
from functools import lru_cache
from pathlib import Path

REVISION = "d9399ad9426d6e78ffd9a6b1792adb91e480776c"
RUNTIME = "1.32.0"
FILES = {
    "LICENSE": "04d0132de5834c563e146ab35fb1610049eeb21c6563f59aa1b9b0eb365dc4c2",
    "indicxlit-decoder.int8.onnx": "ba94caddf41ca54202f4a439677d7a3034f8ed9f32c3ae993d87c6cda3c3140d",
    "indicxlit-latin-vocab.txt": "23ff975af338afc2a6223a53f3e1261eefa4dd3438342aee00a5a76b41f2dea7",
    "indicxlit-encoder.int8.onnx": "c94cd7a2e048da5d6d7f3f46e00dce13a654cb4db7afdeb03d068d730da48ce8",
    "indicxlit-vocab.txt": "313b400545b4b08341ad10c33e2d73baaefb194c18e2d74bcdf00392efcdbea5",
    "indicxlit-latin-decoder.int8.onnx": "2a4d5c65bb619397ed3e807d94afcdb7826ff0d42171d6ea1a694792a9cf7f57",
    "indicxlit-latin-encoder.int8.onnx": "a6f8a8642a3fe05c4619500e5f7aada2d691ba7b91be94d5d6c0902e95bd81c2",
}
LOCK = threading.Lock()


def location():
    return Path(os.getenv("VOICE_XLIT_DIR") or Path.home() / ".voicebench" / REVISION)


def verify(name, data):
    if hashlib.sha256(data).hexdigest() != FILES[name]:
        raise ValueError("Invalid IndicXlit checksum: " + name)
    return data


def setup():
    import httpx

    root = location()
    root.mkdir(exist_ok=True, parents=True)
    for name in FILES:
        p = root / name
        if p.exists():
            verify(name, p.read_bytes())
            continue
        response = httpx.get(
            f"https://huggingface.co/wasi-master/indicxlit-onnx/resolve/{REVISION}/{name}",
            follow_redirects=True,
            timeout=90,
        )
        response.raise_for_status()
        data = verify(name, response.content)
        with p.open("xb") as f:
            f.write(data)
    print("Verified", REVISION, root)


class Model:
    def __init__(self, root, reverse):
        import onnxruntime as ort

        if ort.__version__ != RUNTIME:
            raise RuntimeError("Unexpected ONNX Runtime")
        stem = "indicxlit-" + ("latin-" if reverse else "")

        def artifact(suffix):
            name = stem + suffix
            return verify(name, (root / name).read_bytes())

        lines = artifact("vocab.txt").decode().splitlines()
        self.src = {
            v: i
            for i, v in enumerate(line[2:] for line in lines if line.startswith("s\t"))
        }
        self.tgt = [line[2:] for line in lines if line.startswith("t\t")]
        options = ort.SessionOptions()
        options.intra_op_num_threads = options.inter_op_num_threads = 1
        self.enc, self.dec = [
            ort.InferenceSession(
                artifact(k + ".int8.onnx"), options, providers=["CPUExecutionProvider"]
            )
            for k in ("encoder", "decoder")
        ]

    def _encode(self, word, language):
        import numpy as np

        w = ud.normalize("NFC", word.lower())
        if not w or len(w) > 40:
            return None
        try:
            src = [self.src["__" + language + "__"]] + [self.src[c] for c in w] + [2]
        except KeyError:
            return None
        return self.enc.run(None, {"src": np.array([src], dtype=np.int64)})

    def __call__(self, word, language):
        import numpy as np

        encoded = self._encode(word, language)
        if encoded is None:
            return None
        ck, cv = encoded
        k = v = np.empty((6, 1, 4, 0, 64), dtype=np.float32)
        token = 2
        out = ""
        for i in range(48):
            p, k, v = self.dec.run(
                None,
                dict(
                    token=np.array([[token]], dtype=np.int64),
                    pos=np.array([i], dtype=np.int64),
                    self_k=k,
                    self_v=v,
                    cross_k=ck,
                    cross_v=cv,
                ),
            )
            token = int(p.argmax())
            if token == 2:
                return out or None
            if len(self.tgt[token]) != 1:
                return None
            out += self.tgt[token]
        return None

    def alternatives(self, word, language):
        """Fixed-width sequence beam. Scores are internal log weights, not confidence."""
        import numpy as np

        encoded = self._encode(word, language)
        if encoded is None:
            return []
        ck, cv = encoded
        k = v = np.empty((6, 1, 4, 0, 64), dtype=np.float32)
        width = 8
        beams = [("", 0.0, 2)]
        done = []
        for i in range(48):
            p, k, v = self.dec.run(
                None,
                dict(
                    token=np.array([[t] for _, _, t in beams], dtype=np.int64),
                    pos=np.array([i], dtype=np.int64),
                    self_k=k,
                    self_v=v,
                    cross_k=ck,
                    cross_v=cv,
                ),
            )
            options = []
            for j, (prefix, base, _) in enumerate(beams):
                for t in np.argsort(-p[j], kind="stable")[:width]:
                    value = base + float(p[j, t])
                    if t == 2:
                        if prefix:
                            done.append((value, prefix))
                    elif len(self.tgt[t]) == 1:
                        options.append((value, prefix + self.tgt[t], j, int(t)))
            options = sorted(options, reverse=True)[:width]
            if not options or (done and options[0][0] < max(done)[0] - 4):
                break
            beams = [(w, val, t) for val, w, j, t in options]
            parents = [j for _, _, j, _ in options]
            k, v = k[:, parents], v[:, parents]
        return [
            word
            for value, word in sorted(done, reverse=True)[:width]
            if value >= max(done)[0] - 4
        ]


@lru_cache(maxsize=2)
def session(root, reverse, revision):
    return Model(root, reverse)


def ready():
    from importlib.metadata import PackageNotFoundError, version

    try:
        return (
            all((location() / f).is_file() for f in FILES if f != "LICENSE")
            and version("onnxruntime") == RUNTIME
        )
    except (PackageNotFoundError, OSError):
        return False


def propose(word, language, reverse):
    with LOCK:
        return session(location(), reverse, REVISION)(word, language)


def alternatives(word, language, reverse):
    with LOCK:
        return session(location(), reverse, REVISION).alternatives(word, language)


if __name__ == "__main__":
    setup()
