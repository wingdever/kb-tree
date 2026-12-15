---
description: "Open an editable view for the given URI; the write-side counterpart of viewing content."
描述: "请求打开可编辑视图修改给定 URI 的内容，是查看动作的写入口对应物。"
name: "Edit Intent"
名称: "编辑内容（ACTION_EDIT）"
---

# 编辑内容（ACTION_EDIT）

`ACTION_EDIT` 请求打开一个可编辑视图，修改给定 URI 指向的内容。它是查看动作的写入口对应物，但实际可用的接收方远少于查看，是跨应用的标准意图动作。

## 方向

发送方构造；接收方声明能编辑的 MIME 与 scheme。

## 必需数据

data URI 必需；通常还要 `setType`，帮助接收方判断能否编辑。

## 常用 extras

`EXTRA_TEXT` 可预填文本；编辑结果由接收方 `setResult` 回传修改后的 URI。

## 典型调用

```kotlin
startActivity(
    Intent(Intent.ACTION_EDIT, uri).apply {
    type = "text/plain"
    putExtra(Intent.EXTRA_TEXT, "草稿")
}
)
```

多数第三方应用不声明 EDIT，真实可用的接收方很少，必须有降级路径。

## 权限与导出

不需要权限；修改他人的 `content://` 数据需要对方授予写权限（`FLAG_GRANT_WRITE_URI_PERMISSION`）。

## 常见坑

- 把 EDIT 当成新建使用。
- 没有接收方时不降级，直接崩溃。
- 忽略 `resultCode`，把"打开了界面"当成"已经保存"。

## 边界

EDIT 只表达编辑既有内容，不保证保存语义与冲突处理；新建应使用 `ACTION_CREATE_DOCUMENT` 或自家编辑页。
