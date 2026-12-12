---
description: "Open the corresponding system settings screen: ACTION_PRIVACY_SETTINGS."
描述: "打开隐私设置页面。"
name: "Privacy Settings Intent"
名称: "隐私设置（ACTION_PRIVACY_SETTINGS）"
---

# 隐私设置（ACTION_PRIVACY_SETTINGS）

打开隐私设置页面，用于引导用户查看与调整隐私选项，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

没有 data。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(Intent(Settings.ACTION_PRIVACY_SETTINGS))
```

隐私页在不同 ROM 上差异最大，引导文案不要写死菜单名。

## 权限与导出

不需要权限。

## 常见坑

- 各版本与厂商 ROM 的隐私页内容差别很大。
- 广告标识等隐私开关会影响统计口径，别假设默认值不变。

## 边界

仅作引导入口；具体权限状态用各自 API 查询。
