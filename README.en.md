# GY-NAV Offline Geometry

[简体中文](README.md) · **English**

Turn a line segment in an image into a **heading relative to the camera**, then check which headings several estimates agree on. Everything runs offline. The library takes coordinates and known ground-plane parameters and returns numbers. It neither connects to a game nor sends keyboard or mouse input.

## Where did this come from?

GY-NAV started as a research project using recorded footage of *Sky: Children of the Light* to study path interpretation from a third-person camera. The offline replays raised a concrete question: **if a path looks like it turns right on screen, how far to the right is it on the ground when the camera is tilted or the ground is sloped?** This repository extracts two modules used to compare geometric assumptions, alongside a small set of shareable manual annotations. It is not the full GY-NAV project or an official Sky project.

## What can I use it for?

- **Measure the ground heading of a segment.** Given two pixel points, a known ground-plane normal and a plane offset, `project` returns relative yaw and forward distance. For example, compare whether two ground coordinate frames give different headings for the same image segment.
- **Find agreement between estimates.** `candidates` converts a yaw into integer heading candidates. `shared` returns their intersection and can require that a neighborhood around each returned heading also agrees.
- **Inspect the annotation format.** The [data card](annotations/README.md) and [JSON](annotations/data.json) cover 47 manual visibility, foot-point, and ground-contact labels and 28 paired surface labels. The separate [door and candle box annotations](annotations/boxes/README.md) include 2,588 boxes across 662 labeled frames.

This library does not estimate depth, decide where a character can walk, check obstacle clearance, or control movement. It assumes **384×224** images and a **70° horizontal field of view**. Do not apply the output directly to a different camera calibration.

## Quick start

With Python 3.10+, download the repository and run these commands from its root:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Save this as `demo.py` in the repository root, then run `python demo.py`. The example uses synthetic coordinates, with no images or model downloads.

```python
from gy_nav_geometry.camera_bearing import CENTER, project
from gy_nav_geometry.heading_window import candidates, shared

# Aim from low in the image to a point closer to the horizon.
start = (CENTER[0], 194)
target = (CENTER[0], 163)
bearing = project(start, target, (0, 1, 0), 1.0, "surface")
assert bearing is not None

print(f"Relative yaw: {bearing.yaw:.1f}°")  # 0.0°, straight ahead
print(bearing.span > 0)                    # True, forward distance is positive
print(shared([candidates(bearing.yaw), candidates(6.0)]))
# Integer headings supported by both: [-2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8]
```

## Inputs and outputs

| Name | Meaning |
| --- | --- |
| `first`, `point` | Start and target pixel coordinates measured from the top left. These are points, not bounding boxes. |
| `normal`, `height` | Unit plane normal and plane offset in camera coordinates. The plane satisfies `normal · position = height`. Camera axes are +X right, +Y down, and +Z forward. |
| `mode` | `axis` assumes no camera roll. `surface` takes its reference frame from the fitted plane. `gravity` requires separately supplied camera pitch and roll. |
| `yaw`, `span` | `yaw` is in degrees, positive to the right. `span` is signed forward distance along the plane, in camera-height units. |
| `None` | Invalid input or insufficient geometry, such as an out-of-image point or a ray nearly parallel to the plane. It is not 0°. |

## Release and licenses

- [v0.2.0](https://github.com/chq6666/gy-nav-offline-geometry/releases/tag/v0.2.0) adds the door and candle box sets.
- [v0.1.0](https://github.com/chq6666/gy-nav-offline-geometry/releases/tag/v0.1.0) includes the two geometry modules, four synthetic tests, and 75 manual labels. [Changelog](CHANGELOG.md)
- Code is [MIT](LICENSE). The authored annotations are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 


## v0.3.0: four-frame temporal order weights (experimental)

- [Download the two ONNX weights](https://github.com/chq6666/gy-nav-offline-geometry/releases/tag/v0.3.0), or see the [model card, smoke test, and SHA-256 checksums](models/temporal-order-rgb/MODEL_CARD.md).
- Both RGB checkpoints were trained from scratch as separate cross-date development folds. Each has 31,992 parameters and is 134,808 bytes. The model takes four consecutive RGB frames and scores whether they are in the demonstrated order or reversed. Per-recording macro accuracy was 80.0% and 75.7%, respectively. There was no independent blind test.
- **Scope and disclaimer:** The two ONNX files are the only new model assets. No training data, game screenshots, footage, or input logs are included. The author trained the weights on self-recorded gameplay from Sky: Children of the Light for non-commercial offline research. This project is not affiliated with or endorsed by NetEase or thatgamecompany. Game assets and trademarks belong to their respective rights holders; this release grants no rights to use or redistribute them. The weights are provided as is, without warranties. They do not estimate displacement or depth, issue controls, or support live navigation or game automation.


## v0.4.0: offline inference scheduling and additional research weights

[Release downloads](https://github.com/chq6666/gy-nav-offline-geometry/releases/tag/v0.4.0) · [Runtime sample and tests](runtime/README.md) · [Eight-model card](models/research-weights/MODEL_CARD.md)

**Generic scheduling sample.** A small standard-library-only adaptation of the GN-216 delayed duplicate request, with immutable payloads, isolated mailboxes, a physical-attempt ledger, replay accounting and five synthetic tests. Run without a game, accelerators or third-party libraries:
```bash
cd runtime
python -B demo.py
python -B -m unittest discover -s tests -v
```
Two historical development replay rounds on 26 December dispatched 8,950 frames under about 92.7% mean host CPU load. JPEG-ready to consumer-return p95 was 31.41/30.30 ms and maxima were 47.61/55.63 ms; capture-to-return maxima remained 120.53/115.81 ms. These are single-machine replay measurements, not independent real-world or hardware portability validation.

**Additional weights.** Eight prior research checkpoints: two temporal-neighbor encoders, two hybrid RGB/bidirectional-flow order scorers, two depth students and two shape-loss variants. Input/output contracts, per-fold development metrics including negative results, checksums, teacher attribution and a synthetic CPU smoke test are included. These are not newly trained or deployed models.

Code is MIT; the additional weights are for non-commercial offline research, with no warranty. This release includes no new training images, raw recordings, input logs, external teacher checkpoint or live control integrations. See the [model card](models/research-weights/MODEL_CARD.md) for limitations.
