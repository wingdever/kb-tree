# 通用树扩展：四个批次

日期：2026-11-29。阶段 5 的四个批次全部完成，共新增 27 个节点，`trees/general` 从 20 个节点增至 47 个。

## 统计与因果推断（7）

- 统计学
- 描述统计
- 抽样
- 置信区间
- 假设检验
- 相关与因果
- 混杂

主线是“数据怎么来 → 误差多大 → 结论能说多远”。重点写 95% 置信区间的频率派解释、p 值不是 \(P(H_0 \mid data)\)、控制中介或碰撞变量会制造偏差。

## 地球与气候（6）

- 地球系统
- 辐射平衡
- 温室效应
- 水循环
- 碳循环
- 极端天气

重点区分天气与气候、全球平均与局地、事件与趋势。温室效应不是“盖住热”，碳库大不等于通量小，单次极端事件不能直接证明气候趋势。

## 材料与能源（8）

- 材料科学
- 材料分类
- 力学性能
- 导电与导热
- 能源系统
- 电池
- 电网
- 可再生能源

主线是“结构—工艺—性能—服役”和“资源 → 转换 → 输配 → 储存 → 服务”。重点写强度与韧性不能互替、电导与热导不是同一个量、装机容量不等于发电量、电池是能量/功率/寿命/安全的四角权衡。

## 法律与公共制度（6）

- 法律与公共制度
- 法律体系
- 合同
- 知识产权
- 隐私与数据保护
- 消费者保护

只讲基础概念与判断框架，不做具体法律意见。重点写 jurisdiction、法律位阶、合同成立与救济、知识产权的地域性与期限、数据保护的同意不是唯一依据、消费者保护的例外与举证。

## 结构

- 每个节点都是“目录 + 同名 md”，四字段 front matter。
- 每个节点配 `questions.jsonl`、`links.csv`、`object.json`。
- 四个父节点用 `links.csv` 指向子节点；子节点不写跨节点指引。
- 正文自足，不写“参见”“详见”“本节点”等树结构话术。
- 法律页明确写出“本页只讲概念，不构成法律意见”，避免把通用知识当专业建议。

## 来源

- 统计：OpenStax《Introductory Statistics 2e》、NIST/SEMATECH e-Handbook、Cochrane Handbook。
- 因果：Pearl《Causality》、Hernán & Robins《Causal Inference: What If》。
- 地球：NASA Earth Observatory、USGS Water Cycle、NOAA、IPCC AR6 WG1。
- 材料：OpenStax《Chemistry 2e》、NIST Materials Science and Engineering Division。
- 能源：U.S. DOE Office of Electricity、Solar/Wind/Batteries 页面。
- 法律：Cornell LII Wex、WIPO、European Commission Data Protection、U.S. FTC。
- 置信水平的 95%/99% 已登记到 `number-sources.json`；其余页面避免未核对精确数字。

## 验证

- 全库节点：568。
- `trees/general`：47 个节点，0 错误 0 警告。
- `bash tools/check.sh`：四棵树 0 错误 0 警告。
- 50 条检索评测：recall@5 `1.0`，MRR `0.99`，章节命中 `1.0`，引用支撑 `1.0`。
- 索引：595 条边，2,714 个 alias。

## 边界

- 这是“可公开核验的基础概念”，不是统计、气候、材料、能源或法律的专业教材；推导、代码、区域案例与法律实务留给后续节点。
- 不追求百科化：没有为凑数添加人物、组织、事件评论或个人叙事。
- 新增节点没有强行补 aliases；全库 aliases 覆盖率因节点扩张摊薄，后续按检索缺口补。
