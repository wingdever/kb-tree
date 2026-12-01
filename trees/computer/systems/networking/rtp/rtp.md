---
description: "Providing timestamps, sequence numbers and payload types for real-time audio/video media."
描述: "为音视频实时媒体提供时间戳、序列号与负载类型。"
name: "RTP Real-time Transport Protocol"
名称: "RTP 实时传输协议"
---

# RTP 实时传输协议

## 定义

RTP（Real-Time Transport Protocol）在 IP 网络上承载实时媒体：音频、视频、会议与流媒体。它不负责可靠传输，也不负责拥塞控制；它提供媒体流同步与丢包检测所需的头部信息，常与 RTCP 配合使用。

## 头部关键字段

- **序列号**：每发一个 RTP 包加一，接收端据此检测丢包、乱序与重复。
- **时间戳**：按媒体采样时钟递增，接收端据此按正确节奏播放，并做音视频同步。
- **SSRC**：同步源标识，区分同一会话中的不同媒体源。
- **负载类型（PT）**：标识编码格式与打包方式；动态 PT 通过 SDP 协商。
- **标记位**：例如视频帧结束、音频 talkspurt 开始。

## RTCP 与恢复

RTCP 周期发送发送者报告、接收者报告、SDES 与 BYE，提供丢包率、抖动、往返时延等反馈。RTP 本身不重传；接收端用抖动缓冲吸收网络抖动，丢失的包由解码器做 PLC（丢包隐藏）或由上层 FEC/重传恢复。实时性优先时，重传往往来不及，FEC 与自适应码率更常用。

## 边界

RTP 不加密，需要 SRTP 提供机密性与完整性；它不保证带宽，需要拥塞控制（如 GCC、BBR 思路）与码率自适应。RTP 时间戳不是墙上时钟，不能直接当 UTC 用；跨流同步要靠 RTCP SR 的 NTP 时间映射。RTP 可以组播，但组播本身不保证可靠与拥塞友好。

## 参考资料

- RFC 3550, RTP: A Transport Protocol for Real-Time Applications：https://www.rfc-editor.org/rfc/rfc3550
- RFC 3711, SRTP：https://www.rfc-editor.org/rfc/rfc3711
