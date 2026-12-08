---
description: "How samples are selected and why selection determines what can be inferred."
描述: "样本如何被选出，以及选择方式如何决定可推断的范围。"
name: "Sampling"
名称: "抽样"
---

# 抽样

## 定义

抽样是从目标总体中选取一部分单位进行观察的过程。总体是你要下结论的对象，抽样框是实际可抽取的名单或路径，样本是被观察的那部分。三者不一致，是调查偏差最常见的来源。

## 概率抽样与非概率抽样

- **简单随机抽样**：每个单位有已知且相等的入样概率；需要完整抽样框。
- **分层抽样**：先按层划分，再在层内抽样；适合层间差异大、层内差异小的总体。
- **整群抽样**：以群为单位抽取，再观察群内单位；成本低，但群内相关性会放大方差。
- **系统抽样**：按固定间隔抽取；若名单存在周期，可能产生系统性偏差。
- **非概率抽样**：便利、配额、自愿响应、雪球等。可以探索，但不能自动代表总体。

## 误差与样本量

抽样误差来自样本随机性，可用标准误估计；非抽样误差来自覆盖、无响应、测量与录入，公式通常估不出来。比例估计的粗略样本量为：

\[ n \approx \frac{z^2 p(1-p)}{e^2} \]

其中 \( z \) 是置信水平对应的分位数，\( p \) 是预期比例，\( e \) 是允许误差。总体较小时还要加有限总体校正。样本量大只能减小抽样误差，不能抵消选择偏差。

## 常见坑与边界

- 抽样框缺失：目标总体包含的人或单位根本不在名单里，样本再随机也覆盖不到。
- 无响应偏差：愿意回答的人与不回答的人系统性不同；响应率低时，样本代表性要打问号。
- 忽略设计权重：分层、整群、不等概率抽样需要权重与设计效应，不能按简单随机样本算标准误。
- 便利样本冒充总体：平台用户、志愿者、内部员工都不是“公众”的同义词。
- 只追求大样本：一千万条有偏数据仍然有偏；先保证覆盖与选择机制，再谈样本量。

## 一句话主线

**样本能不能用，先看它从哪个框里、以什么概率被选中。**

## 参考资料

- OpenStax, Introductory Statistics 2e：https://openstax.org/details/books/introductory-statistics-2e
- NIST/SEMATECH, e-Handbook of Statistical Methods：https://www.itl.nist.gov/div898/handbook/
- Cochrane Handbook for Systematic Reviews of Interventions：https://training.cochrane.org/handbook/current
