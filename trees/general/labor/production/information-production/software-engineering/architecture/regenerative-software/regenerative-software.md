---
description: "Regenerative software: code as a derived artifact and the system's durable intent as the real asset in the AI era"
描述: "再生式软件：在 AI 时代把代码视为可再生的派生物，把系统意图与可验证行为视为真正资产"
name: "Regenerative Software"
名称: "再生式软件"
---

# 再生式软件（Regenerative Software）

再生式软件是 Chad Fowler 在 2025–2026 年提出的一套软件架构主张，也是他面向 O'Reilly 写作的书名。它源自公开连载的 **The Phoenix Architecture** 系列，目前书稿以 early release 形式存在，正式出版信息以出版社书目为准。它不是某个具体框架或工具链，而是一组在“生成代码近乎免费、验证代码仍然昂贵”的前提下，重新安排系统里**什么该持久、什么可丢弃**的原则。

## 核心命题

传统软件经济假定：写代码很贵，保留代码很便宜，所以代码是资产，维护是美德。生成式 AI 把前半句反转了：生产变便宜，理解、评估和治理没有变便宜。继续按旧假设扩大代码量，只会加速熵增。

再生式软件把**系统**与**代码库**分开。系统由行为、接口、数据、不变量和运行包络定义；代码只是表达这些约束的一种载体，而且是可替换的载体。于是维护让位于再生，原地升级让位于替换，代码审查让位于对规格、计划和评估的审查。目标不是让代码不朽，而是让**意图不朽**。

## 五个特征

- **边界持久**：接口、契约和数据格式比任何实现活得久。
- **评估独立**：正确性由可运行的评估定义，不由某份代码定义。
- **替换常态化**：自动化假设“替换是正常事件”，而不是例外。
- **接受腐化**：明确承认代码会过期、漂移、变得不可理解。
- **文化上能删**：删除、重写、重新开始不被当成失败。

这样的系统里，故障是局部的，恢复是快的，改进来自迭代而不是保存。

## 论证展开的几个方向

第一是把代码看作**派生制品**：它是由规格、约束、计划和评估共同生成的产物，而不是决策的永久仓库。第二是给出四个不可删除的原语：规格、评估、上下文边界和来源记录；四者共同划出“可以安全删除并重建”的再生粒度。第三是把评估抬到真正的代码库位置：区分随实现生灭的临时测试、跨实现存活的持久评估，以及在生产中持续运行的活评估。第四是承认不同部分该以不同速度变化：界面和工作流可以频繁再生，身份、账本、安全边界和治理逻辑必须慢下来。

## 与既有实践的关系

这套主张并非凭空出现。不可变基础设施、演进式架构、测试先行、契约优先、领域驱动设计都提供了零件；生成式 AI 改变的是这些实践的经济权重。过去“接口要清晰”是良好卫生，现在它是系统能否持续替换的前提。反过来，再生式软件也不是“每天把所有代码删掉重写”：它主张的是稳定边界之后的**局部替换**，而不是全局失忆。

## 适用边界

再生式软件不是无条件正确的通用方案。没有可执行评估、意图只存在于代码和人的脑子里、或者组件属于密码学、协议解析、性能热点、受监管与安全关键路径时，盲目再生是冒险。它把成本从“生产代码”转移到了“写规格、建评估、做治理”，这笔账必须真实付得起。书中的立场更接近一个决策框架：先问什么必须在替换后仍然成立，再问替换是否比维护更便宜。

## 参考资料

- Chad Fowler, The Phoenix Architecture 系列（2025-12 起连载）：https://chadfowler.com/regenerative-software/
- Chad Fowler, Regenerative Software（该系列首篇，2025-12-21）：https://chadfowler.com/regenerative-software/3majnyfydzs2y/
- Chad Fowler, The Phoenix Primitives（2026-04-13）：https://chadfowler.com/regenerative-software/3mjfruwwuck2d/
- O'Reilly Media, Regenerative Software（Chad Fowler，early release；正式版信息以出版社书目为准）
- Heavybit, Third Loop Ep. #11: Durable Systems, Disposable Code（2026-08-25）：https://www.heavybit.com/library/podcasts/third-loop/ep-11-durable-systems-disposable-code-with-chad-fowler
