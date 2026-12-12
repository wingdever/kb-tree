---
description: "Hand a piece of text or a file to another app; the action behind the system share sheet."
描述: "把一段文本或一个文件交给其他应用处理，是系统分享面板的入口动作。"
name: "Send Intent"
名称: "分享内容（ACTION_SEND）"
---

# 分享内容（ACTION_SEND）

`ACTION_SEND` 把一段内容交给其他应用处理，是系统分享面板背后的标准意图动作，也是最常见的跨应用投递方式。

## 方向

发送方构造并启动；接收方声明能接收的 MIME。

## 必需数据

必须 `setType`（如 `text/plain`、`image/*`）；内容放 `EXTRA_TEXT`（文本）或 `EXTRA_STREAM`（单个 `content://` URI）。

## 常用 extras

`EXTRA_TEXT`、`EXTRA_STREAM`、`EXTRA_SUBJECT`、`EXTRA_TITLE`；多个文件改用 `ACTION_SEND_MULTIPLE`。

## 典型调用

```kotlin
val send = Intent(Intent.ACTION_SEND).apply {
    type = "text/plain"
    putExtra(Intent.EXTRA_TEXT, "要分享的文本")
}
startActivity(Intent.createChooser(send, "分享到"))
```

传文件必须用 `FileProvider` 的 `content://` 并加 `FLAG_GRANT_READ_URI_PERMISSION`。

## 权限与导出

不需要权限；读取自己的私有文件要通过 `FileProvider` 授权，直接暴露 `file://` 会抛 `FileUriExposedException`。

## 常见坑

- `setType` 与 `setData` 会互相清空，导致 MIME 丢失。
- 接收方按 MIME 过滤，type 写成 `*/*` 会匹配到不合适的应用。
- 大文件被多个接收方各复制一份，内存与存储峰值叠加。

## 边界

分享是单向投递，没有回执；`createChooser` 的 `IntentSender` 只能告诉你用户选了谁，不能告诉你是否成功。
