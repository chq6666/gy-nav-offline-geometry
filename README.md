# GY-NAV Offline Geometry

从 GY-NAV 独立拆出的离线 Python 几何组件。给定图像中的线段、相机高度和已知地面平面，计算线段的相对偏航角和沿地面切向的距离；也可比较多个估计共同支持的整数航向。

- `camera_bearing.project`：支持 axis、surface 和 gravity 三种参考系；gravity 模式必须另给相机俯仰角和横滚角。
- `heading_window`：计算候选航向与共同区间，保留间断，不跨空档插值。

原始实现使用 384×224 的图像和 70° 水平视场；不要把这些参数当成通用相机标定值。结果不代表碰撞安全或导航可达性。本仓库不包含游戏客户端连接、录屏、键鼠控制、训练数据或模型权重。

## 用合成数据跑测试

Python 3.10+：

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## License

MIT，仅适用于此包所含代码与文档。
