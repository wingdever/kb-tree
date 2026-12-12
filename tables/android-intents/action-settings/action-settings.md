---
description: "Open the corresponding system settings screen: ACTION_SETTINGS."
描述: "打开系统设置首页。"
name: "Settings Intent"
名称: "系统设置首页（ACTION_SETTINGS）"
---

# 系统设置首页（ACTION_SETTINGS）

打开系统设置首页，是引导用户自助修改配置的通用入口，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

没有 data。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(Intent(Settings.ACTION_SETTINGS))
```

首页只是入口，具体开关在各自子页。

## 权限与导出

不需要权限。

## 常见坑

- 只能到首页，找不到具体设置项。
- 用户可能只停留几秒就返回，别把跳转当成配置完成。

## 边界

只做跳转，不读取也不修改设置；具体项用对应的细分动作。
