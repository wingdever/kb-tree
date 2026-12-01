---
description: "A family of algorithms that reduces the discrete Fourier transform from quadratic to linearithmic time."
描述: "把离散傅里叶变换从平方级降到对数线性级的算法族。"
name: "Fast Fourier Transform"
名称: "快速傅里叶变换"
---

# 快速傅里叶变换

## 定义

离散傅里叶变换（DFT）把长度 \(N\) 的时域序列 \(x[n]\) 变成频域序列 \(X[k]\)：

\[
X[k]=\sum_{n=0}^{N-1}x[n]\,e^{-j2\pi kn/N},\qquad k=0,1,\ldots,N-1
\]

直接按定义计算需要 \(N^2\) 次复数乘法。快速傅里叶变换（FFT）不是某一个固定公式，而是一族利用旋转因子的周期性与对称性，把 DFT 分解成更小 DFT 再合并的算法。1965 年 Cooley 与 Tukey 的论文让这一方法进入通用计算实践。

## 蝶形与分治

以基 2 的时间抽取（DIT）为例，把输入按偶数项和奇数项拆开：

\[
X[k]=G[k]+W_N^k H[k],\qquad X[k+N/2]=G[k]-W_N^k H[k]
\]

其中 \(G[k]\)、\(H[k]\) 分别是偶数项与奇数项的长度 \(N/2\) DFT，\(W_N^k=e^{-j2\pi k/N}\) 是旋转因子。两个长度为 \(N/2\) 的结果只通过一次复数乘法和两次加减组合成一个蝶形；递归下去，就得到 \(M=\log_2 N\) 级、每级 \(N/2\) 个蝶形的结构。

基 2 DIT 通常先把输入做位反转排列，再逐级合并，输出为自然序；基 2 DIF 则输入自然序、输出位反转。两者的计算量同阶，差别在数据排列与内存访问。

## 复杂度

当 \(N\) 是 2 的幂时，基 2 FFT 的复数乘法量约为 \((N/2)\log_2 N\)，复数加法量为 \(N\log_2 N\)，总量级为 \(O(N\log N)\)，显著低于直接 DFT 的 \(O(N^2)\)。\(N\) 越大，节省越明显。

## 适用边界

- 基 2 只是最常见情形；长度不是 2 的幂时，可用混合基、Bluestein 或补零，但补零会改变频率采样间隔，不等于提高真实分辨率。
- FFT 计算的是离散傅里叶变换；要分析连续信号的物理频率，还要考虑采样率、窗函数、泄漏与栅栏效应。
- 实数输入通常用实 FFT（rFFT），只计算一半频谱并利用共轭对称，能省一半左右的计算与存储。
- 浮点 FFT 有舍入误差；定点实现要评估动态范围、溢出与信噪比。

## 参考资料

- Cooley, Tukey, An algorithm for the machine calculation of complex Fourier series（1965）：https://doi.org/10.1090/S0025-5718-1965-0178586-1
