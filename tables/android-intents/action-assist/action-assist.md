---
description: "Launch the assistant app the user has chosen for the device."
描述: "唤起系统当前设定的助理应用。"
name: "Assist Intent"
名称: "唤起助理（ACTION_ASSIST）"
---

# 唤起助理（ACTION_ASSIST）

`ACTION_ASSIST` 唤起系统当前设定的助理应用，是长按 Home 或手势进入助理时使用的意图动作。

## 方向

系统或应用发起；用户在系统中选定的助理应用接收。

## 必需数据

没有 data，也没有必需 MIME。

## 常用 extras

可以带当前上下文，但没有跨应用统一契约，接收方不保证读取。

## 典型调用

```kotlin
startActivity(Intent(Intent.ACTION_ASSIST))
```

没有设定助理时可能没有任何反应，调用前用 `resolveActivity` 判断更稳。

## 权限与导出

不需要权限；助理归属由用户在系统设置里决定，应用不能抢占。

## 常见坑

- 假设一定有助理应用。
- 不同厂商实现差异大，上下文 extra 常被忽略。
- 后台应用发起会被启动限制拦下。

## 边界

只表达"请求助理"，不保证由谁处理；要做自己的语音入口，用 Activity 或浮窗更可控。
