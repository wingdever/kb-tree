---
description: "Using Bode and Nyquist plots to analyze gain, phase, bandwidth and closed-loop stability."
描述: "用 Bode/Nyquist 图分析增益、相位、带宽与闭环稳定性。"
name: "Frequency Response and Stability Margins"
名称: "频率响应与稳定裕度"
---

# 频率响应与稳定裕度

## 定义

在控制系统中，频率响应描述 LTI 系统对正弦输入的稳态响应：输入频率为 `ω` 时，输出幅度被放大/衰减多少、相位移动多少。把 `s = jω` 代入传递函数得到 `G(jω)`，幅值 `|G(jω)|` 与相角 `∠G(jω)` 随频率变化。

## Bode 图

Bode 图把幅值和相位分别画在对数频率轴上。幅值用 dB：`20 log10|G|`。典型环节的斜率：

- 积分 `1/s`：-20 dB/dec，相位 -90°；
- 一阶惯性 `1/(1+sT)`：高频 -20 dB/dec，相位从 0° 趋向 -90°；
- 一阶微分 `1+sT`：+20 dB/dec，相位趋向 +90°；
- 二阶振荡：低频 0 dB，高频 -40 dB/dec，相位趋向 -180°，阻尼比决定谐振峰。

转折频率是时间常数的倒数；手绘渐近线先定低频斜率与增益，再在每个转折频率改变斜率。

## 稳定裕度

**增益裕度**是相位达到 -180° 时，幅值还能增加多少 dB 才到 0 dB；**相位裕度**是幅值穿越 0 dB 时，相位离 -180° 还有多少度。相位裕度小，阶跃响应超调大、振荡多；增益裕度小，参数漂移就容易失稳。

**Nyquist 图**把 `G(jω)` 画在复平面，用包围 `-1` 点的圈数判断闭环稳定性；它比 Bode 更适合处理右半平面极点与条件稳定系统。Nyquist 判据 `Z = N + P`，`P` 是开环右极点，`N` 是顺时针包围 `-1` 的圈数。

## 边界

频率响应是线性时不变、稳态正弦下的结论；非线性、时变、大信号饱和不能用它直接判断。延迟 `e^{-sT}` 只改变相位、不改变幅值，低频看似稳定、高频相位裕度会被延迟吃掉。带宽高不等于抗噪好：带宽越宽，噪声与执行器动作越容易被放大。

## 参考资料

- MIT OCW, Frequency Response：https://ocw.mit.edu/courses/6-302-feedback-systems-spring-2007/pages/lecture-notes/
- Wikipedia, Bode plot：https://en.wikipedia.org/wiki/Bode_plot
- Wikipedia, Nyquist stability criterion：https://en.wikipedia.org/wiki/Nyquist_stability_criterion
