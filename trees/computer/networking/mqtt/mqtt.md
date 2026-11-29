---
description: "A lightweight publish/subscribe messaging protocol with a broker."
描述: "基于发布/订阅与 broker 的轻量消息传输协议。"
name: "MQTT"
名称: "MQTT"
---

# MQTT

## 定义

MQTT 是面向低带宽、不稳定网络与资源受限设备的发布/订阅协议。客户端不直接互发消息，而是连接 broker，向 topic 发布消息或订阅 topic；broker 负责路由、会话与 QoS。

## 核心概念

- **Broker**：消息中枢，维护连接、订阅关系、会话与保留消息。
- **Topic**：斜杠分层的主题名，例如 `home/room1/temperature`；支持 `+` 单层通配与 `#` 多层通配。
- **QoS 0/1/2**：至多一次、至少一次、恰好一次。QoS 1 可能重复，QoS 2 用四次握手避免重复但开销更大；端到端语义还取决于 broker 与客户端实现。
- **Retained**：broker 保留该 topic 的最后一条消息，新订阅者立即收到；适合状态量，不适合高频事件流。
- **Will**：客户端异常断开时由 broker 发布遗嘱消息，用于离线告警。
- **Clean Session / Session Expiry**：决定断开后订阅与未确认消息是否保留。

## 连接与安全

标准端口 1883（明文 TCP），8883（TLS）；WebSocket 走 8083/8084 等。生产环境应启用 TLS、客户端认证与 ACL，按 topic 前缀限制发布/订阅权限。MQTT 不是“消息队列”意义上的持久化队列；broker 的会话保留有限，关键业务要自己做持久化与幂等。

## 边界

MQTT 适合遥测、状态同步与命令下发，不适合大文件、强顺序事务与复杂查询。QoS 2 也不等于业务幂等：重复发布、重连、会话恢复都可能造成重复处理。topic 设计要避免过深与过度通配，否则 broker 路由与权限管理会变复杂。

## 参考资料

- MQTT 官方：https://mqtt.org/
- OASIS, MQTT Version 5.0 规范：https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html
