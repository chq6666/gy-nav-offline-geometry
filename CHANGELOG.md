# Changelog

## v0.2.0

- 新增四批门和蜡烛框选标注：662 帧、2,588 个框。
- Add four annotated door and candle sets: 662 labeled frames and 2,588 boxes.
- 仅发布框和类别，不含截图，不能直接训练目标检测器。 / Labels only; no image pixels or ready-to-train detector dataset.

## v0.1.0

首个公开研究版本：

- 离线像素到地面偏航换算，以及多个离散朝向估计的交集。
- 4 项合成测试，覆盖水平地面、镜像、非法输入和航向窗口。
- 47 条人工脚点/接地标注及 28 条双区域地表标注，含独立数据说明。
- 不包含原始录屏、截图、模型权重或控制代码。
