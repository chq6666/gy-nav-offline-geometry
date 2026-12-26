# GY-NAV additional ONNX research weights / 额外研究权重
These are eight previously unpublished experimental checkpoints, not fresh training on 26 December. Two dates are separate development folds: date in the filename is the evaluation date, not the training date. Neither fold is an independent blind test. All eight are self-produced ONNX graphs; no original frames, teacher checkpoint, training arrays, input logs, production control, or personal identifiers are included. The models are made available for non-commercial offline research, as in v0.3.0. Code is MIT, but that does not change the scope of the weights. No claim of suitability for control, navigation, collision avoidance, or real-world safety is made.

这 8 份 ONNX 来自既有开发实验，并非 12 月 26 日新训练的模型。文件日期为验证录像拍摄日，训练来自另一日。两日都参与研究开发，无独立盲测。本次只提供模型、合成输入示例及汇总指标；不发布训练图像、录屏、按键、教师权重或生产控制代码。与 v0.3.0 一致，权重仅供非商业离线研究，源码 MIT 不改变权重用途。输出不能当成真实位置、物理距离、是否可通行或控制依据。

| File family | Input | Output | Trainable parameters | Bytes per model |
|---|---|---|---:|---:|
| rank | uint8 RGB [N,56,96,3] | float32 [N,96] unit embedding | 10,228 | 48,570 |
| hybrid | uint8 RGB [N,4,56,96,3] + float32 signed flow [N,3,4,6,2] | float32 [N] signed order score | 50,552 | 212,282 |
| depth | uint8 RGB [N,56,96,3] | float32 [N,56,96] teacher approximation | 92,149 | 413,370 |
| shape | same as depth | same as depth | 92,149 | 413,370 |

RGB values are 0–255, channel order RGB, height before width. Resizing to 96×56 is required (area interpolation in the research workflow). All exported graphs contain their own normalization. The rank model is a temporal-neighbor embedding: compare cosine similarity, not meters. Hybrid optical flow is the half-difference of forward and reverse Farneback flow for each adjacent pair, spatially pooled to 4×6 cells; see smoke_test.py. Score favors the supplied demonstrated order versus its reversal; it is neither probability nor a statement about forward motion. Depth / shape are small CNN encoder-decoders trained to approximate outputs of a fixed external teacher; the shape version adds relative low-frequency shape loss. Their output is not calibrated depth in the game or outside it.

## Historical development metrics / 历史开发评测
Individual fold metrics, averaged by recording in each evaluation where applicable; latency p95 is one-thread component CPU in the original developer's local environment, not end-to-end or a benchmark from the smoke test.

| Family / metric | dev 20261026 | dev 20261027 | component p95 ms (26 / 27) |
|---|---:|---:|---:|
| rank macro rank accuracy | 98.20% | 85.39% | 1.200 / 1.339 |
| fixed RGB comparison for rank | 99.49% | 91.81% | — |
| hybrid order macro accuracy | 85.92% | 77.10% | 5.939 / 5.987 |
| depth student AbsRel (teacher reference) | 0.2605 | 0.4600 | 4.105 / 2.929 |
| median-depth baseline AbsRel | 0.6315 | 0.3485 | — |
| shape student shape MAE (teacher reference) | 0.1384 | 0.2082 | 3.002 / 3.390 |
| original depth student shape MAE | 0.1290 | 0.1958 | — |

The rank model loses to fixed RGB on both folds. The hybrid model improves over the prior pure-RGB order checkpoints on both development folds, but stationary camera turning can also get positive scores. The depth learner loses to the median baseline on one fold and the shape loss does not improve shape MAE over the corresponding original student on either fold. These negative results are intentionally retained: do not promote a model on the strength of a good split, do not use these results to suggest physical safety, and do not compare rank accuracy, order accuracy, and depth error as if they measured the same task.

## Provenance and teacher / 来源与教师
The rank encoder and hybrid order model were trained from scratch on self-recorded RGB frames; no pretrained checkpoint, semantic labels, or action recordings were used. The depth and shape students were initialized locally and trained on continuous estimates made by Depth Anything V2 Metric VKITTI Small (ViT-S; outdoor VKITTI, max depth 80), using only 96×56 RGB thumbnails as student inputs. The teacher is credited here: https://huggingface.co/depth-anything/Depth-Anything-V2-Metric-VKITTI-Small and https://github.com/DepthAnything/Depth-Anything-V2/tree/main/metric_depth . The exact official teacher file SHA-256 is 9203e538d35255c90dda4b7fedb47ff33fe725497bcca3b1e53b3a65ee63f0cb; its published license is Apache-2.0 and the official source license is https://github.com/DepthAnything/Depth-Anything-V2/blob/main/LICENSE . No third-party checkpoint or teacher source is redistributed here. The student loss compares to teacher values rather than ground truth; scene-specific scale, fine obstacles, vegetation, lighting, and occlusions are not trustworthy.

## Run / 运行
From this directory:
```bash
python -m pip install numpy onnxruntime opencv-python-headless
python -B smoke_test.py
sha256sum -c SHA256SUMS
```
The smoke script uses generated noise shifted by pixels, verifies hashes, output shape, finite outputs, rank-vector norms and hybrid reversal antisymmetry. It does not recreate historical accuracy, timing, or the training procedure. The training data is not provided; these checkpoints allow inference and comparison but full historical training reproduction is not provided.

This release is unaffiliated with NetEase or thatgamecompany. It grants no rights to game assets or trademarks. Weights are provided as is, without warranty. Do not treat any experimental output as a movement or control decision.
