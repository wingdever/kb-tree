---
description: "Knowledge tree for embedding model selection and training"
描述: "嵌入模型：选型、训练与检索质量"
name: "Embedding Models"
名称: "嵌入模型"
---

# 嵌入模型

> 检索效果的上限先由向量空间决定：索引参数只能在小范围内调优，换模型才是换了一套语义坐标系。

本主题已拆成 3 个子知识点目录，每个自成一个目录、目录内放同名 md。

> 本文引用核对截至 2026-11-29；嵌入模型 涉及的价格、额度、模型名与 API 形态以所引官方页面为准。

## 失败模式与边界

- **只看公开榜单选模型**：不测业务语料，榜单高分不代表本领域召回好。
- **换模型不重建索引**：维度或语义空间不兼容，旧向量变成噪声。
- **把 embedding 当生成模型**：它只给相似度，不保证事实正确，不能替代检索后的阅读与核验。
- **边界**：精确 ID、代码符号、日期数字、超长文档，单靠向量不够；需要关键词或结构化过滤兜底。

## 一句话主线

先选对语义坐标系，再谈索引参数；模型换一代，检索上限才可能换一层。

## 参考资料

- Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks：https://arxiv.org/abs/1908.10084
- MTEB: Massive Text Embedding Benchmark：https://arxiv.org/abs/2210.07316
