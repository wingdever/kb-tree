---
description: "Levels, representations, models and task frameworks in natural language processing."
描述: "自然语言处理的层级、表示、模型与任务框架。"
name: "NLP Knowledge System"
名称: "NLP 知识体系"
---

# NLP 知识体系

## 定义

NLP 知识体系不是一堆模型名，而是从语言单位到任务的层次：词法、句法、语义、篇章、语用；每一层有表示方法、模型与评价指标。理解这个层次，才能判断一个任务需要什么知识，而不是盲目套大模型。

## 语言层次

- **词法**：分词、词性、命名实体、形态；中文分词有歧义与未登录词。
- **句法**：短语结构、依存句法、成分分析；决定谁修饰谁。
- **语义**：词义消歧、语义角色、实体链接、情感；从字面到含义。
- **篇章**：指代消解、连贯、话题、摘要；跨句信息整合。
- **语用**：意图、对话行为、上下文；会话系统必须处理。

## 表示与模型

离散表示：one-hot、词袋、TF-IDF；分布式表示：word2vec、GloVe、上下文嵌入（ELMo、BERT）；生成式：seq2seq、Transformer、LLM。统计模型包括 n-gram、HMM、CRF、LDA；神经网络包括 RNN、CNN、Transformer。传统特征工程与预训练微调不是互相替代，而是不同数据规模下的选择。

## 任务与评价

分类（情感、意图）、序列标注（NER、POS）、抽取（关系、事件）、生成（翻译、摘要、对话）、检索（BM25、向量检索）、问答。指标包括准确率、F1、BLEU、ROUGE、MRR、命中率；生成任务还要人工评估事实性与流畅度。数据泄漏、标注不一致、领域偏移会让指标虚高。

## 边界

NLP 任务没有统一“理解”：大模型能生成流畅文本，不等于事实正确或推理可靠。中文分词、低资源语言、领域术语、长文档与多轮对话仍是难点。评价指标不能完全代表用户体验；上线要关注延迟、成本、安全与可解释性。

## 参考资料

- Jurafsky & Martin, Speech and Language Processing：https://web.stanford.edu/~jurafsky/slp3/
- Stanford CS224n：https://web.stanford.edu/class/cs224n/
- ACL Anthology：https://aclanthology.org/
