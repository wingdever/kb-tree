---
description: "Describing LTI input-output relations with rational functions in the Laplace domain."
描述: "用拉普拉斯域有理函数描述 LTI 系统的输入输出关系。"
name: "Transfer Functions and Block Diagrams"
名称: "传递函数与方框图"
---

# 传递函数与方框图

## 定义

在控制系统中，传递函数 `G(s)` 是零初始条件下输出拉普拉斯变换与输入拉普拉斯变换之比。它把 LTI 系统的微分方程变成代数关系，便于分析极点、零点、串联/并联/反馈与稳定性。

## 形式与极点零点

有理传递函数写成 `G(s) = N(s)/D(s)`，`N` 的根是零点，`D` 的根是极点。极点位置决定自然响应：左半平面极点衰减，右半平面极点发散，虚轴上极点等幅振荡（临界）。零点影响响应形状与相位，不直接决定稳定性。

## 方框图与梅森公式

方框图把系统拆成前向通路、反馈通路与相加点。负反馈闭环：

```text
G_closed(s) = G(s) / (1 + G(s)H(s))
```

其中 `G` 是前向通路，`H` 是反馈通路。梅森增益公式把复杂信号流图化简为：

```text
T = (Σ P_k Δ_k) / Δ
```

`P_k` 是第 k 条前向通路增益，`Δ` 是图行列式 `1 - ΣL_i + ΣL_iL_j - ...`，`Δ_k` 是删去与第 k 条通路接触的环后的余子式。它适合手工分析多环系统，但环的“接触”判断要准确。

## 边界

传递函数只对 LTI、零初始条件成立；非线性、时变、初始状态非零要用状态空间或仿真。极点分析是“输入输出”意义下的稳定性，内部隐藏模态可能因零极点对消而不可见；闭环实现还要考虑可观测性与可控制性。

## 参考资料

- MIT OCW, Feedback Systems：https://ocw.mit.edu/courses/6-302-feedback-systems-spring-2007/
- Wikipedia, Transfer function：https://en.wikipedia.org/wiki/Transfer_function
- Wikipedia, Mason's gain formula：https://en.wikipedia.org/wiki/Mason%27s_gain_formula
