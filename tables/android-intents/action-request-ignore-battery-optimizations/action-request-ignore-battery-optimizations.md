---
description: "Ask the user to exempt the app from battery optimizations."
描述: "请求把应用加入电池优化白名单。"
name: "Request Ignore Battery Optimizations Intent"
名称: "电池优化白名单（ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS）"
---

# 电池优化白名单（ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS）

`ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` 请求把应用加入电池优化白名单，是影响后台存活能力的特殊授权意图动作。

## 方向

发送方指定包；系统对话框接收。

## 必需数据

data 用 `package:` URI 指明要豁免的包。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(
    Intent(Settings.ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS,
    Uri.parse("package:$packageName"))
)
```

用户拒绝后仍要能工作，不能把白名单当必要条件。

## 权限与导出

需要 `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`；Google Play 对该权限有严格政策，只有少数应用类别可用。

## 常见坑

- 滥用会被商店拒审。
- 用户拒绝后功能直接不可用。
- 以为进了白名单就不会被系统或厂商清理。

## 边界

只适用于确实需要长时后台的场景（通话、健康监测等）；一般后台任务用 WorkManager 与前台服务。
