---
description: "Broadcast when the screen turns on; it can only be registered at runtime."
描述: "屏幕点亮时广播，只能在运行时注册。"
name: "Screen On Intent"
名称: "屏幕点亮（ACTION_SCREEN_ON）"
---

# 屏幕点亮（ACTION_SCREEN_ON）

`ACTION_SCREEN_ON` 在屏幕点亮时广播，常用于刷新可见内容或统计使用时长，是典型的只能运行时注册的意图动作。

## 方向

系统发送；应用在运行时注册接收器。

## 必需数据

必须用 `registerReceiver` 在运行时注册，清单声明收不到。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
val filter = IntentFilter(Intent.ACTION_SCREEN_ON)
registerReceiver(screenReceiver, filter)
// onPause 或 onDestroy 里 unregisterReceiver(screenReceiver)
```

注册与注销要成对出现，否则泄漏接收器。

## 权限与导出

不需要权限。

## 常见坑

- 写进 manifest 却一直不触发。
- 在回调里做重活，影响亮屏响应。
- 忘记在 `onPause` 注销导致泄漏。

## 边界

只表示屏幕状态，不代表用户正在使用应用；前后台判断用生命周期回调。
