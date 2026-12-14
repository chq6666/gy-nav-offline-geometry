# GY-NAV 058 · RGB temporal order

[中文说明](../../README.md#v030四帧时序判别权重实验版) · [English overview](../../README.en.md#v030-four-frame-temporal-order-weights-experimental)

The model compares a four-frame sequence with its reversal. Positive scores favor the supplied order, negative scores its reversal, and scores near zero are inconclusive. The score is not a calibrated probability. Motion of the camera, on-screen animation, or lighting changes can influence it; the model does not tell whether the player is moving forward.

| Model | Development evaluation date | Training windows (other date) | Macro accuracy by recording |
|---|---|---:|---:|
| [rgb-dev-20261026.onnx](rgb-dev-20261026.onnx) | 2026-10-26 | 562 | 80.0% |
| [rgb-dev-20261027.onnx](rgb-dev-20261027.onnx) | 2026-10-27 | 335 | 75.7% |

The fold date names the **evaluation** date, not the training date. Training used seven self-recorded traversal clips across the two dates, with 942 unique source frames and 897 overlapping training windows in total across both folds. Frame order supplied the training signal; no model checkpoint, semantic labels, or input commands were used for training. Both dates are development data, not an independent test set. These weights are for non-commercial offline research; see either README for the scope and disclaimer.

## CPU smoke test

Install Python packages `numpy` and `onnxruntime`. With the ONNX file in your current directory, run this snippet. It uses synthetic frames, not gameplay. It checks the input/output contract, not accuracy.

```python
import numpy as np
import onnxruntime as ort

session = ort.InferenceSession(
    "rgb-dev-20261026.onnx", providers=["CPUExecutionProvider"]
)
rgb = np.random.default_rng(32).integers(
    0, 256, (1, 4, 56, 96, 3), dtype=np.uint8
)
score = session.run(["score"], {"rgb": rgb})[0]
reverse = session.run(["score"], {"rgb": rgb[:, ::-1].copy()})[0]
assert score.shape == (1,) and np.isfinite(score).all()
assert np.allclose(score, -reverse, atol=1e-6)
print(score, reverse)
```

Input `rgb` is `uint8` in `[batch, 4, 56, 96, 3]` order (height before width); output `score` is one number per batch item.

## SHA-256

See [SHA256SUMS](SHA256SUMS). Run `sha256sum -c SHA256SUMS` where available, or compare the output of `Get-FileHash -Algorithm SHA256 *.onnx` in PowerShell.
