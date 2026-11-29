---
description: "A deep learning framework centered on dynamic graphs and tensor autograd."
描述: "以动态图与张量自动微分为核心的深度学习框架。"
name: "PyTorch"
名称: "PyTorch"
---

# PyTorch

## 定义

PyTorch 是以张量（Tensor）和自动微分（autograd）为核心的深度学习框架。它默认动态计算图：前向执行时记录操作，反向按记录求梯度；调试时可以像普通 Python 程序一样断点、打印、改控制流。

## 核心概念

- **Tensor**：多维数组，带 dtype、device、shape；CPU/GPU 迁移用 `.to(device)`。
- **autograd**：`requires_grad=True` 的张量记录操作，`loss.backward()` 求梯度，`optimizer.step()` 更新，`optimizer.zero_grad()` 清梯度。
- **nn.Module**：网络层容器，管理参数、子模块、前向；`state_dict` 是参数与缓冲区的字典。
- **Dataset/DataLoader**：数据集抽象与批量加载，支持 shuffle、num_workers、collate。
- **优化器**：SGD、Adam、AdamW 等；学习率调度器调整步长。
- **设备与精度**：`cuda`、`mps`、CPU；`autocast` 混合精度，`GradScaler` 防下溢。

## 训练循环

典型步骤：取 batch → 前向 → 算 loss → 清梯度 → 反向 → 更新 → 记录。验证/测试要 `model.eval()` 与 `torch.no_grad()`，避免 dropout/BN 训练行为与多余梯度。保存推荐 `state_dict` 而不是整个模型对象；加载要匹配结构、设备与版本。

## 边界

PyTorch 不是“自动训练器”：数据管道、显存、分布式、评估与部署都要自己设计。GPU 显存碎片、batch 过大、未释放计算图、`num_workers` 过多都可能 OOM。动态图灵活但图优化与导出受限；`torch.compile`、ONNX、TorchScript 各有算子与动态形状限制。版本升级可能改 API 与默认行为，复现要锁版本与种子。

## 参考资料

- PyTorch 官方教程：https://pytorch.org/tutorials/
- PyTorch 文档：https://pytorch.org/docs/stable/index.html
- PyTorch `nn.Module`：https://pytorch.org/docs/stable/generated/torch.nn.Module.html
