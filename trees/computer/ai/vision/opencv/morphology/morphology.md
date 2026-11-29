---
description: "Erosion, dilation, opening, closing and gradients with structuring elements."
描述: "用结构元素对图像做腐蚀、膨胀、开闭与梯度。"
name: "Morphological Transformations"
名称: "形态学转换"
---

# 形态学转换

## 定义

形态学操作用一个结构元素（kernel）在图像上滑动，按局部像素的最小/最大值或逻辑组合改变形状。它最常用于二值图，也可用于灰度图；核心不是“滤波”，而是按几何形状腐蚀、膨胀、连接或分离区域。

## 基本操作

- **腐蚀**：取结构元素覆盖区域的最小值，二值图下亮区缩小、暗区扩大；可去掉小亮点、断开细连接。
- **膨胀**：取最大值，二值图下亮区扩大；可填补小孔、连接断裂。
- **开运算**：先腐蚀后膨胀，去掉小噪点、分离粘连物体，但会平滑边界。
- **闭运算**：先膨胀后腐蚀，填小洞、连接邻近区域，但会保留大结构。
- **形态学梯度**：膨胀减腐蚀，突出边界；对灰度图表示亮度变化剧烈程度。
- **顶帽**：原图减开运算，提取比背景亮的小区域。
- **黑帽**：闭运算减原图，提取比背景暗的小区域。

## 结构元素

`cv2.getStructuringElement(shape, ksize)` 生成矩形、椭圆、十字核；形状决定“按什么方向”腐蚀/膨胀。核越大，效果越强，但细节丢失与计算量增加。迭代次数等价于重复应用；边界处理用 `borderType` 控制。

OpenCV 函数：`cv2.erode`、`cv2.dilate`、`cv2.morphologyEx`，操作枚举是 `MORPH_OPEN`、`MORPH_CLOSE`、`MORPH_GRADIENT`、`MORPH_TOPHAT`、`MORPH_BLACKHAT`。

## 边界

形态学对噪声敏感：核太大可能把目标一起腐蚀掉；开运算去噪也会去掉细小目标。二值图阈值选择直接影响结果；灰度形态学的“最小/最大”不是边缘检测。彩色图应逐通道处理或先转灰度/HSV，不能把三通道当单通道。结构元素形状与方向要按目标几何选择，不能照搬固定核。

## 参考资料

- OpenCV 形态学：https://docs.opencv.org/4.x/d9/d61/tutorial_py_morphological_ops.html
- OpenCV `morphologyEx`：https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html
