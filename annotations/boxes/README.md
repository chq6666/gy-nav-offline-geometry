# 门和蜡烛框选标注 / Door and Candle Bounding Boxes

四批由项目作者标注的 YOLO 框，合计 **662 张标注帧、2,588 个框**。这是仅标注版，不附原始游戏画面，不能直接训练或评估目标检测器。

Four author-annotated YOLO box sets: **662 labeled frames and 2,588 bounding boxes**. This is an annotation-only release. Without matching images, it is not a trainable object-detection dataset.

| 文件 / File | 场景 / Group | 帧 / Frames | 框 / Boxes |
| --- | --- | ---: | ---: |
| [home_evening.json](home_evening.json) | 遇境晚景 / Evening hub | 317 | 1,217 |
| [home_morning.json](home_morning.json) | 遇境早景 / Morning hub | 187 | 1,033 |
| [prairie_lit.json](prairie_lit.json) | 云野、已点蜡烛 / Prairie, lit candles | 88 | 198 |
| [prairie_unlit.json](prairie_unlit.json) | 云野、未点蜡烛 / Prairie, unlit candles | 70 | 140 |

每个文件的 `classes` 是本批次的类别表，编号从 0 开始；各批编号不能直接混用。 `frames` 按各批原有文件顺序列出，每帧包含若干 `[class_id, cx, cy, w, h]`，框中心和宽高按图像尺寸归一化。原始文件名、路径和图像均未包含。统一了 `villege_door` 的拼写为 `village_door`，不改变原标签的类别索引或框坐标。

Each file has its own zero-based `classes` list; do not mix numeric IDs across groups without remapping by name. The `frames` array follows the within-group file order, with `[class_id, cx, cy, w, h]` rows normalized to image width and height. The export omits original filenames, paths, and image pixels. It normalizes the spelling `villege_door` to `village_door` without altering class indices or box coordinates.

这些标注来自连续录屏，**不能把相邻帧随机拆成训练和独立测试**。如另行取得合法的匹配画面，应按录制段或日期分组划分并检查近重复。历史派生的门模型和蜡烛模型训练副本未重复计入；模型预测和无标签截图未计入。

Adjacent frames are correlated. If matching images are obtained with appropriate permission, split by recording session or date and check near duplicates. This export excludes duplicate training copies, model predictions, and unlabeled screenshots.

标注许可 / Annotation license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 署名 / Attribution: **chq6666 / GY-NAV**. 不涵盖未附带的游戏素材 / No license is granted for game assets not included here.
