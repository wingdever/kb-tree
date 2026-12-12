---
description: "Open the corresponding system settings screen: ACTION_ACCESSIBILITY_SETTINGS."
描述: "打开无障碍设置，引导用户手动开启无障碍服务。"
name: "Accessibility Settings Intent"
名称: "无障碍设置（ACTION_ACCESSIBILITY_SETTINGS）"
---

# 无障碍设置（ACTION_ACCESSIBILITY_SETTINGS）

打开无障碍设置页，引导用户手动开启无障碍服务，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

没有 data。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
```

服务开关需要用户手动确认，跳转只完成前半程。

## 权限与导出

不需要权限。

## 常见坑

- 以为可以代码开启无障碍，实际只能用户手动授权。
- 服务被系统或用户关闭后不会通知应用，需自行复查。

## 边界

只做引导；无障碍能力适合辅助与自动化，不适合当作绕过权限的手段。
