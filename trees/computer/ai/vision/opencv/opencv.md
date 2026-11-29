---
description: "An open-source computer vision library for image processing, features and video."
描述: "开源计算机视觉库，提供图像处理、特征与视频接口。"
name: "OpenCV"
名称: "OpenCV"
---

# OpenCV

## 定义

OpenCV 是开源计算机视觉库，提供图像读写、颜色空间、滤波、形态学、几何变换、特征检测、目标跟踪、视频分析、相机标定与部分 DNN 推理接口。它跨 C++、Python、Java 等语言，底层多为优化过的 C++ 实现。

## 核心数据结构

`cv::Mat` 是图像/矩阵容器：数据指针、行数列数、通道数、步长与类型。图像通常是 `H×W×C` 的 `uint8`，颜色默认 BGR 而不是 RGB；Python 里是 NumPy 数组。ROI 是视图，修改 ROI 可能影响原图；需要独立副本时用 `clone()`。

## 常用处理

- **颜色/空间**：`cvtColor` 转灰度、HSV、Lab；HSV 对光照变化更适合颜色分割。
- **滤波**：均值、高斯、中值、双边；去噪与保边有取舍。
- **形态学**：腐蚀、膨胀、开闭、梯度、顶帽/黑帽；用于二值图去噪、连通、填洞。
- **几何**：缩放、旋转、仿射、透视变换；插值方式影响质量与速度。
- **边缘/特征**：Canny、Sobel、ORB、SIFT；特征匹配用于拼接、跟踪、定位。
- **视频**：`VideoCapture` 读帧、`VideoWriter` 写视频；时间戳与帧率要自己维护。

## 边界

OpenCV 不是深度学习框架：DNN 模块能加载 ONNX 等模型，但训练要用 PyTorch/TensorFlow。`cv2.imshow` 需要 GUI 后端，服务器/无显示环境要用 headless 版。BGR/RGB 混用、`uint8` 溢出、ROI 视图共享、通道顺序错误是最常见 bug。多线程调用同一 `Mat` 要自己同步。

## 参考资料

- OpenCV 官方文档：https://docs.opencv.org/
- OpenCV Python 教程：https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html
- OpenCV `Mat`：https://docs.opencv.org/4.x/d3/d63/classcv_1_1Mat.html
