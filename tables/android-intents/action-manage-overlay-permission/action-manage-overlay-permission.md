---
description: "Open the overlay permission screen so the user can allow drawing over other apps."
描述: "跳到悬浮窗权限页，让用户开启显示在其他应用上层。"
name: "Manage Overlay Permission Intent"
名称: "悬浮窗权限（ACTION_MANAGE_OVERLAY_PERMISSION）"
---

# 悬浮窗权限（ACTION_MANAGE_OVERLAY_PERMISSION）

`ACTION_MANAGE_OVERLAY_PERMISSION` 跳到悬浮窗权限页，让用户为应用开启"显示在其他应用上层"，是特殊授权类意图动作。

## 方向

发送方构造 `package:` URI；系统设置接收。

## 必需数据

data 为 `package:` URI 可直达本应用。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
if (!Settings.canDrawOverlays(this)) {
    startActivity(
        Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
            Uri.parse("package:$packageName"))
    )
}
```

跳转前后都用 `canDrawOverlays` 检查，用户可能直接返回。

## 权限与导出

跳转不需要权限；使用悬浮窗需要 `SYSTEM_ALERT_WINDOW`，只能由用户手动授予。

## 常见坑

- 跳转后不复查，用户没开也继续走。
- 部分 ROM 页面路径不同。
- 把悬浮窗当后台常驻手段，会被系统清理。

## 边界

只解决授权入口；悬浮窗不适合承载核心功能，容易被厂商策略限制。
