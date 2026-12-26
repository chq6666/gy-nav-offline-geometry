# Changelog

## v0.2.0

- 新增四批门和蜡烛框选标注：662 帧、2,588 个框。
- Add four annotated door and candle sets: 662 labeled frames and 2,588 boxes.

## v0.1.0

首个公开研究版本：

- 离线像素到地面偏航换算，以及多个离散朝向估计的交集。
- 4 项合成测试，覆盖水平地面、镜像、非法输入和航向窗口。
- 47 条人工脚点/接地标注及 28 条双区域地表标注，含独立数据说明。
- 不包含原始录屏、截图、模型权重或控制代码。


## v0.4.0

- 新增离线推理调度、请求隔离、回放统计与合成故障测试；附历史研发评测及限制。
- 新增 8 份历史 ONNX 研究权重，包含时序表征、光流混合、深度蒸馏及形状变体，附模型卡、校验和及 CPU 合成测试。
- Add a generic offline scheduling and replay sample; release eight historical experimental model checkpoints with per-fold results and checksums. No new raw data or game-control integration.
