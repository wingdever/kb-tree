---
description: "Ask the most suitable app to display a URI; the generic action behind deep links, web pages and files."
描述: "用最合适的应用展示一个 URI，是深链、网页与文件打开的通用动作。"
name: "View Intent"
名称: "查看内容（ACTION_VIEW）"
---

# 查看内容（ACTION_VIEW）

`ACTION_VIEW` 表达"用最合适的应用展示这个 URI"，是深链、打开网页、打开文件、跳地图与拨号面板的通用意图动作。

## 方向

发送方构造并启动；接收方声明能处理的 scheme 或 MIME。

## 必需数据

data URI 必需（`https`、`geo`、`content` 等）；MIME 可选，给了会缩小候选范围。

## 常用 extras

没有必需 extra；可用 `CATEGORY_BROWSABLE` 限定只由浏览器处理。

## 典型调用

```kotlin
startActivity(
    Intent(Intent.ACTION_VIEW, Uri.parse("https://developer.android.com"))
)
```

传 `content://` 时加 `FLAG_GRANT_READ_URI_PERMISSION`，否则接收方读不到数据。

## 权限与导出

不需要权限。分享自己的文件必须用 `FileProvider` 生成 `content://` 并授权；`file://` 在 Android 7 起会抛 `FileUriExposedException`。

## 常见坑

- 设备上没有处理方时抛 `ActivityNotFoundException`。
- 假设一定有浏览器，在定制设备或精简系统上会失败。
- 把 `geo:`、`tel:` 当成一定可用，可用性随设备类型变化。

## 边界

只负责打开，不返回结果；需要拿到用户选择的内容应使用 `ACTION_GET_CONTENT` 或 `ACTION_OPEN_DOCUMENT`。
