---
description: "Open the corresponding system settings screen: ACTION_SECURITY_SETTINGS."
描述: "打开安全设置页面，常用于引导用户设置锁屏。"
name: "Security Settings Intent"
名称: "安全设置（ACTION_SECURITY_SETTINGS）"
---

# 安全设置（ACTION_SECURITY_SETTINGS）

打开安全设置页面，常用于引导用户设置锁屏或查看安全状态，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

没有 data。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(Intent(Settings.ACTION_SECURITY_SETTINGS))
```

锁屏设置完成后返回应用仍需自行复查状态。

## 权限与导出

不需要权限。

## 常见坑

- 页面结构随版本变化，入口位置不稳定。
- 无锁屏设备的判断要用 KeyguardManager，而不是猜页面状态。

## 边界

只跳转，不做安全策略设置；企业设备策略走 DevicePolicyManager。
