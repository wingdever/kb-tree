---
description: "Send content to apps handling a specific URI scheme, such as mailto or smsto."
描述: "向指定 scheme 的应用发送内容，最典型是 mailto 与 smsto。"
name: "Sendto Intent"
名称: "按协议发送（ACTION_SENDTO）"
---

# 按协议发送（ACTION_SENDTO）

`ACTION_SENDTO` 向指定 scheme 的应用发送内容，最典型的是 `mailto:` 与 `smsto:`，它比 `ACTION_SEND` 更精确，是跨应用的标准意图动作。

## 方向

发送方指定 scheme 与参数；对应应用接收。

## 必需数据

data URI 的 scheme 必须明确（`mailto:`、`smsto:`、`tel:`）；不要再设 MIME，否则会与 scheme 匹配冲突。

## 常用 extras

邮件用 `EXTRA_EMAIL`、`EXTRA_CC`、`EXTRA_BCC`、`EXTRA_SUBJECT`、`EXTRA_TEXT`；短信一般直接写在 `smsto:` 的 body 参数里。

## 典型调用

```kotlin
val intent = Intent(Intent.ACTION_SENDTO).apply {
    data = Uri.parse("mailto:")
    putExtra(Intent.EXTRA_EMAIL, arrayOf("a@example.com"))
    putExtra(Intent.EXTRA_SUBJECT, "主题")
    putExtra(Intent.EXTRA_TEXT, "正文")
}
```

`data` 必须非空，只写 action 不写 scheme 匹配不到任何应用。

## 权限与导出

不需要权限。

## 常见坑

- 同时 `setType` 与 `setData`，两者互相清空。
- 多个邮件应用且无默认时会弹选择器。
- `mailto:` 参数未编码导致正文被截断。

## 边界

只把内容交给对应应用，不保证发送成功；要程序化发邮件需要自己的 SMTP 或后端服务。
