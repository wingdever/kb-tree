---
description: "Open the corresponding system settings screen: ACTION_WIRELESS_SETTINGS."
描述: "打开无线与网络设置页面。"
name: "Wireless Settings Intent"
名称: "无线与网络设置（ACTION_WIRELESS_SETTINGS）"
---

# 无线与网络设置（ACTION_WIRELESS_SETTINGS）

打开无线与网络设置页面，适合引导用户处理连接问题，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

没有 data。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(Intent(Settings.ACTION_WIRELESS_SETTINGS))
```

网络类问题优先引导到具体子页，总入口容易让人迷路。

## 权限与导出

不需要权限。

## 常见坑

- Wi-Fi、蓝牙、移动网络在新版本被拆到不同子页。
- 飞行模式会同时关闭多个开关，排查顺序应从总开关开始。

## 边界

只到网络设置总入口；具体开关用对应 API 或子页。
