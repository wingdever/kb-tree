---
description: "Brain-computer interfaces: neural signal acquisition, decoding, paradigms, applications and governance"
描述: "脑机接口：神经信号采集、解码、范式、应用与治理"
name: "Brain-Computer Interface"
名称: "脑机接口"
---

# 脑机接口

脑机接口（Brain-Computer Interface，BCI）是在大脑与外部设备之间建立直接的信息通路：从神经活动里提取意图或状态，转成设备命令，再把结果以视觉、听觉、触觉或电刺激等方式反馈给使用者。它不是一个单点设备，而是一条**采集—解码—执行—反馈**的闭环。

## 基本闭环

| 环节 | 做什么 | 关键问题 |
|---|---|---|
| 采集 | 用电极、光学或磁场传感器记录神经活动 | 信号带宽、信噪比、侵入性、长期稳定性 |
| 预处理 | 滤波、去伪迹、对齐时间、归一化 | 工频、眼电/肌电、运动伪迹、个体差异 |
| 解码 | 从特征映射到意图、状态或连续控制量 | 泛化、校准、延迟、在线稳定性 |
| 映射与执行 | 把解码结果变成光标、机械臂、轮椅、语音等命令 | 控制维度、错误代价、安全限幅 |
| 反馈 | 视觉/听觉/触觉/电刺激把结果返回使用者 | 延迟、可感知性、闭环稳定性 |

闭环意味着使用者会调整自己的策略，系统也会随会话漂移；离线准确率高不等于在线可用。评价 BCI 必须看“人在回路”的表现。

## 两条路线

- **非侵入式**：EEG、MEG、fNIRS 等从颅外记录。EEG 便携、便宜、无手术风险，但空间分辨率低、易受伪迹影响；MEG 信号质量好但设备庞大；fNIRS 便携但时间分辨率慢。
- **侵入式**：ECoG、皮层内微电极阵列等直接接触皮层或植入脑内。信号质量与空间分辨率高，能解码精细运动或语音，但需要手术，存在感染、免疫反应、电极退化与长期维护问题。
- **混合与半侵入**：硬膜下 ECoG、血管内电极、外周神经接口等，在侵入性与信号质量之间取折中。

不同范式对应不同信号与任务，没有“最好的 BCI”，只有与场景匹配的 BCI：医疗闭环优先信号质量与安全，消费级交互优先无创、低成本和易用。

## 能力边界

BCI 的应用目前可靠做的是**从有限神经活动中解码有限意图或状态**：光标移动、选择、简单机械臂控制、语音解码、神经反馈等。它不能读心，不能稳定读取复杂思想、记忆或人格；对复杂语义、跨任务泛化和长期免校准仍有明显限制。

多数植入式 BCI 仍处于研究或临床试验阶段；是否可用于临床，要以监管批准、适应证和机构伦理审查为准，不能拿实验室演示当成熟医疗器械。

## 伦理与治理

BCI 把神经数据、身体自主与设备安全绑在一起：神经数据敏感、同意可能随病情变化、设备可能影响动作或情绪、试验结束后使用者可能失去已获得的通信能力。治理要覆盖知情同意、数据最小化、设备安全、试验后访问、公平可及与责任归属。

## 一句话主线

脑机接口是“采集神经信号—解码意图—执行命令—反馈结果”的闭环系统；侵入式与非侵入式在信号质量、风险与便携性之间取舍，当前能力集中在有限意图与状态解码，落地必须同时过技术、临床与伦理三道门。

## 参考资料

- Zhang et al., Brain–computer interfaces: the innovative key to unlocking neurological conditions（2024）：https://pmc.ncbi.nlm.nih.gov/articles/PMC11392146/
- Invasive Brain-Computer Interfaces: A Critical Assessment of Current Developments and Future Prospects（2024）：https://pmc.ncbi.nlm.nih.gov/articles/PMC12671281/
- Silva et al., The speech neuroprosthesis, Nature Reviews Neuroscience（2024）：https://doi.org/10.1038/s41583-024-00819-9
- NIH BRAIN Initiative：https://braininitiative.nih.gov/
