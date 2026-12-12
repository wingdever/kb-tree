---
description: "Open the corresponding system settings screen: ACTION_APPLICATION_DETAILS_SETTINGS."
描述: "跳到指定包的应用详情页，用户可在那里改权限、通知与存储。"
name: "Application Details Settings Intent"
名称: "应用详情页（ACTION_APPLICATION_DETAILS_SETTINGS）"
---

# 应用详情页（ACTION_APPLICATION_DETAILS_SETTINGS）

跳到本应用或指定包的应用详情页，用户可在那里改权限、通知与存储，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

data 必须是 `package:` URI，通常写自己的包名。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(
    Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName"))
)
```

该页面是用户改权限最常去的地方，引导语要说清点哪一项。

## 权限与导出

不需要权限。

## 常见坑

- 包名拼错会显示"应用不存在"。
- 权限被永久拒绝后只能靠这一页恢复，文案要给出路径。

## 边界

只负责把用户送到门口；权限被拒后仍要在应用内解释原因。
