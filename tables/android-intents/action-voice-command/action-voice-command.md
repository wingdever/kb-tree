---
description: "Request the voice command interface, typically in car and hands-free scenarios."
描述: "请求启动语音命令界面，多见于车载与免手操作场景。"
name: "Voice Command Intent"
名称: "语音命令（ACTION_VOICE_COMMAND）"
---

# 语音命令（ACTION_VOICE_COMMAND）

`ACTION_VOICE_COMMAND` 请求启动语音命令界面，多见于车载与免手操作场景的标准意图动作。

## 方向

发送方发起；声明该动作的应用接收。

## 必需数据

没有 data。

## 常用 extras

没有标准契约，行为由接收方定义。

## 典型调用

```kotlin
startActivity(Intent(Intent.ACTION_VOICE_COMMAND))
```

设备上常常没有应用声明它，必须捕获 `ActivityNotFoundException`。

## 权限与导出

不需要权限；麦克风权限由接收方申请。

## 常见坑

- 多数设备没有接收方，直接崩溃。
- 把它当成语音识别 API。
- 行为高度依赖厂商定制。

## 边界

不是语音识别能力；需要识别用系统 `SpeechRecognizer` 或自建语音链路。
