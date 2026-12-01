---
description: "An open-source instant messaging server and multi-platform SDK family."
描述: "开源的即时通信服务端与多端 SDK 体系。"
name: "OpenIM"
名称: "OpenIM"
---

# OpenIM

## 定义

OpenIM 是即时通信领域的开源 IM 服务端项目，通常由接入网关、逻辑服务、消息存储、推送与多端 SDK 组成，目标是把用户、好友、群组、会话、消息、已读与离线推送做成可自托管的服务。具体模块名与部署方式随版本变化，使用前要以当前官方文档为准。

## 架构关注点

- **接入与鉴权**：长连接网关、Token、设备与多端登录策略。
- **消息路由**：单聊/群聊、会话序列号、消息 ID、撤回与已读。
- **存储**：消息表与离线队列、媒体对象存储、冷热分离。
- **推送**：离线推送适配 APNs/FCM/厂商通道，在线走长连接。
- **SDK**：iOS/Android/Web/Server 多端，负责连接、重连、同步与本地缓存。

## 自托管判断

自托管 IM 要看：协议是否开放、SDK 维护状态、消息可靠性设计、水平扩展、监控与备份、合规与审计、端到端加密是否支持。开源不等于零成本：长连接容量、存储、推送通道与运维都要投入。社区版与企业版功能边界要提前确认。

## 边界

OpenIM 不是“部署完就有微信级体验”：弱网重连、多端同步、群扩容、消息漫游、反垃圾与合规都要按业务补。不同版本 API 可能变化，升级要读迁移说明。端到端加密、服务端搜索与机器人审核之间存在取舍，不能假设默认全支持。

## 参考资料

- OpenIM 官方文档：https://docs.openim.io/
- OpenIM GitHub：https://github.com/openimsdk/open-im-server
- OpenIM SDK：https://docs.openim.io/sdks/
