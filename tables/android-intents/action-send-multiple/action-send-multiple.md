---
description: "Share several items at once, with a list of content URIs in EXTRA_STREAM."
描述: "一次分享多个内容项，EXTRA_STREAM 放一组 content URI。"
name: "Send Multiple Intent"
名称: "分享多项内容（ACTION_SEND_MULTIPLE）"
---

# 分享多项内容（ACTION_SEND_MULTIPLE）

`ACTION_SEND_MULTIPLE` 一次分享多个内容项，是批量投递的标准意图动作。

## 方向

发送方构造；接收方声明能接收的公共 MIME。

## 必需数据

`setType` 必需，且应是所有项的公共类型（如 `image/*`）；`EXTRA_STREAM` 放 `ArrayList<Uri>`。

## 常用 extras

`EXTRA_STREAM`（列表）、`EXTRA_TEXT`、`EXTRA_SUBJECT`、`EXTRA_TITLE`。

## 典型调用

```kotlin
val uris = arrayListOf(uri1, uri2)
val send = Intent(Intent.ACTION_SEND_MULTIPLE).apply {
    type = "image/*"
    putParcelableArrayListExtra(Intent.EXTRA_STREAM, uris)
    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
}
```

每个 URI 都要单独可读，授权标记会统一附加。

## 权限与导出

与 `ACTION_SEND` 相同；所有 `content://` 都要授予读权限。

## 常见坑

- 逐项类型不一致时，部分应用只取第一项。
- 数量上限由接收方决定，超出部分被静默丢弃。
- 一次传太多 URI 会触发 `TransactionTooLargeException`。

## 边界

不保证顺序与完整性；大批量文件应改用自有上传通道，或分批投递。
