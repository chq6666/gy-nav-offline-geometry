# GY-NAV Offline Geometry

**简体中文** · [English](README.en.md)

把画面里的一段路径换算成**相对镜头的方向**，再判断几种估计有多少共同支持的朝向。整个工具离线运行：输入坐标和已知地面参数，输出数字，不连接游戏，也不会操作键鼠。

## 从哪里来？

GY-NAV 原本是用《光遇》录像研究第三人称视角下的路径判断的项目。做离线回放时有个具体问题：**同一条路，在相机倾斜或地面有坡度时，屏幕上看着向右，换算到地面上究竟偏右多少？** 这个仓库抽出了当时用于比较不同几何假设的两个模块，以及可公开的人工复核标注。它不是整个 GY-NAV，也不是《光遇》官方项目。

## 可以用来做什么？

- **复核两点对应的地面方向。** 给定两个像素点、相机离参考面的高度和已知地面法向量，`project` 返回相对偏航角及前向距离。比如：比较同一段线在两种地面坐标系里会不会被判断成不同方向。
- **检查多个估计是否支持同一个朝向。** `candidates` 把单个偏航角变成整数角候选，`shared` 求共同支持的角度；可要求周围一圈角度也都满足条件。
- **查看人工判读长什么样。** [标注数据及说明](annotations/README.md)含 47 条可见性、脚点及接地判读和 28 条双区域地表判读。另有 [门和蜡烛框选标注](annotations/boxes/README.md)：662 帧、2,588 个框。

不适合拿来直接预测深度、寻找可走路线或控制角色，也不能判断会不会撞上障碍。代码预设图像为 **384×224**、水平视场为 **70°**；自己的相机参数不同时不要直接套用结果。

## 30 秒试跑

需要 Python 3.10+。下载仓库源码并在仓库根目录运行：

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

也可以把下面这段存成仓库根目录的 `demo.py`，运行 `python demo.py`。示例只用合成坐标，不依赖外部图片或模型。

```python
from gy_nav_geometry.camera_bearing import CENTER, project
from gy_nav_geometry.heading_window import candidates, shared

# 从画面下方沿中线指向更接近地平线的点。
start = (CENTER[0], 194)
target = (CENTER[0], 163)
bearing = project(start, target, (0, 1, 0), 1.0, "surface")
assert bearing is not None

print(f"相对偏航：{bearing.yaw:.1f}°")  # 0.0°，正前方
print(bearing.span > 0)                   # True，前向距离为正
print(shared([candidates(bearing.yaw), candidates(6.0)]))
# 两个估计都支持的整数朝向：[-2, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8]
```

## 输入和输出怎么读？

| 参数或输出 | 含义 |
| --- | --- |
| `first`、`point` | 起点和目标像素坐标，从左上角计；不是区域框。 |
| `normal`、`height` | 在相机坐标系里的单位地面法向量，以及参考面相对相机的偏移量；地面满足 `normal · position = height`。相机坐标 +X 向右、+Y 向下、+Z 向前。 |
| `mode` | `axis` 假定无横滚；`surface` 由拟合平面确定方向基准；`gravity` 需要额外传入独立得到的俯仰和横滚角。 |
| `yaw`、`span` | `yaw` 是度数，正值向右；`span` 是沿参考面前向的带符号距离，以相机高度为单位。 |
| `None` | 输入不合法或几何条件不足，例如像素越界、射线近乎平行于地面；不要当成 0°。 |

## 版本与许可

- **v0.2.0**：新增 662 帧门和蜡烛框选标签，共 2,588 个框，标注与数据集。 [下载 v0.2.0](https://github.com/chq6666/gy-nav-offline-geometry/releases/tag/v0.2.0)
- **v0.1.0**：两块离线几何代码、4 项合成测试、75 条人工标注。[版本说明](CHANGELOG.md) · [下载 v0.1.0](https://github.com/chq6666/gy-nav-offline-geometry/releases/tag/v0.1.0)
- 源码使用 [MIT](LICENSE)；自制标注使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。


## v0.3.0：四帧时序判别权重（实验版）

- [下载两份 ONNX 权重](https://github.com/chq6666/gy-nav-offline-geometry/releases/tag/v0.3.0)，或查看 [模型卡、运行示例和 SHA-256](models/temporal-order-rgb/MODEL_CARD.md)。
- 这是两份从零训练的纯 RGB 交叉开发折，每份 31,992 个参数、134,808 字节。输入是四帧连续的 RGB 图像，输出是偏向正序或倒序的分数。跨日开发评估按录像平均，分别为 80.0% 和 75.7%；没有独立盲测。
- **使用范围与免责声明：** 本次新增模型文件只有两份权重，不附训练数据、游戏截图、视频或按键记录。模型使用项目作者自行录制的《光遇》通行画面训练，仅作非商业离线研究。本项目与网易、thatgamecompany 无关联，也不代表其认可或授权；游戏画面及商标的相关权利归其权利人。本发布不授予游戏素材的使用或再分发权。模型按现状提供，不保证准确性或适用性；它不输出位移、深度或控制指令，不用于实机导航或自动操作游戏。

 
## v0.4.0：实时视觉推理调度与研究权重

[下载发布包](https://github.com/chq6666/gy-nav-offline-geometry/releases/tag/v0.4.0) · [调度工具使用说明](runtime/README.md) · [新增 8 份模型卡](models/research-weights/MODEL_CARD.md)

**通用调度示例：** 针对实时视觉推理的尾延迟问题，独立抽取了同输入延迟补算、独立任务邮箱和物理请求账本，配套回放统计与 5 项合成测试。无需游戏、GPU、NPU 或任何第三方库即可试跑：
```bash
cd runtime
python -B demo.py
python -B -m unittest discover -s tests -v
```
在 12 月 26 日 GN-216 的两轮历史开发回放中，整机 CPU 均值约 92.7%，累计派发 8,950 帧；JPEG 就绪至主线程取回 p95 为 31.41/30.30 ms，最大 47.61/55.63 ms。原采集起算最大帧龄仍为 120.53/115.81 ms；这不是独立实机验收或通用硬件性能。

**额外权重：** 发布两份时序邻近编码器、两份 RGB + 双向光流时序判别、两份单目深度学生、两份形状损失变体。全部是历史研究模型，不是新部署模型。各自均有输入输出契约、按折开发指标、失败结果、SHA-256 与合成输入运行示例；深度学生的第三方教师来源及许可证明确列在模型卡中。

源码 MIT，新增权重仅供非商业离线研究。不包含新的训练画面、原始数据、实时输入链路、教师权重或游戏控制；不授予游戏素材权利，不提供实机导航或安全保证。参见 [模型卡](models/research-weights/MODEL_CARD.md)。
