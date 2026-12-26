"""Offline synthetic smoke test for the eight research checkpoints."""
from hashlib import sha256
from pathlib import Path
import cv2
import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parent
DAYS = ("20261026", "20261027")


def flow(frames):
    """Training-compatible signed RGB-derived 4x6 flow cells."""
    if frames.shape != (4, 56, 96, 3) or frames.dtype != np.uint8:
        raise ValueError("Expected four 56x96 RGB uint8 frames")
    luma = [cv2.cvtColor(im, cv2.COLOR_RGB2GRAY) for im in frames]
    out = []
    for left, right in zip(luma, luma[1:]):
        f = cv2.calcOpticalFlowFarneback(left, right, None, .5, 2, 15, 3, 5, 1.2, 0)
        r = cv2.calcOpticalFlowFarneback(right, left, None, .5, 2, 15, 3, 5, 1.2, 0)
        out.append(((f-r)*.5).reshape(4,14,6,16,2).mean(axis=(1,3), dtype=np.float64))
    return np.asarray(out, dtype=np.float32)


def main():
    expected = {}
    for row in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, name = row.split()
        expected[name] = digest
    rng = np.random.default_rng(32)
    base = rng.integers(0, 256, (56,96,3), dtype=np.uint8)
    rgb = np.stack([np.roll(base, i, axis=1) for i in range(4)])
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = opts.inter_op_num_threads = 1
    for kind in ("rank", "hybrid", "depth", "shape"):
        for day in DAYS:
            name = f"{kind}-dev-{day}.onnx"
            b = (ROOT / name).read_bytes()
            if sha256(b).hexdigest() != expected[name]:
                raise ValueError(f"Checksum mismatch: {name}")
            sess = ort.InferenceSession(b, opts, providers=["CPUExecutionProvider"])
            if kind == "hybrid":
                a, = sess.run(["score"], {"rgb": rgb[None], "flow": flow(rgb)[None]})
                rev = rgb[::-1].copy()
                b, = sess.run(["score"], {"rgb": rev[None], "flow": flow(rev)[None]})
                assert a.shape == (1,) and np.isfinite(a).all()
                assert np.allclose(a, -b, atol=1e-5)
            else:
                a, = sess.run(["embedding" if kind == "rank" else "depth"], {"rgb": base[None]})
                assert a.shape == ((1, 96) if kind == "rank" else (1, 56, 96))
                assert np.isfinite(a).all()
                if kind == "rank":
                    assert np.allclose(np.linalg.norm(a, axis=1), 1, atol=1e-5)
            print(f"{name}: passed")


if __name__ == "__main__":
    main()
