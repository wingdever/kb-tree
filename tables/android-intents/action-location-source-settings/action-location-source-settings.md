---
description: "Open the corresponding system settings screen: ACTION_LOCATION_SOURCE_SETTINGS."
描述: "打开系统定位开关页面。"
name: "Location Source Settings Intent"
名称: "定位设置（ACTION_LOCATION_SOURCE_SETTINGS）"
---

# 定位设置（ACTION_LOCATION_SOURCE_SETTINGS）

打开系统定位开关页面，用于引导用户打开定位，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

没有 data。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(Intent(Settings.ACTION_LOCATION_SOURCE_SETTINGS))
```

系统定位与单应用授权是两层，跳转只解决第一层。

## 权限与导出

不需要权限。

## 常见坑

- 打开页面不等于已授权应用定位。
- 用户开了系统定位但拒绝应用定位，两种情况要分开提示。

## 边界

只解决系统定位是否开启；应用级授权仍走运行时权限。
