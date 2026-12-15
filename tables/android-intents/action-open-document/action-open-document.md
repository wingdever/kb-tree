---
description: "Open an existing document through the system file picker with a persistable content URI."
描述: "通过系统文件选择器打开已有文档，返回可持久授权的 content URI。"
name: "Open Document Intent"
名称: "打开文档（ACTION_OPEN_DOCUMENT）"
---

# 打开文档（ACTION_OPEN_DOCUMENT）

`ACTION_OPEN_DOCUMENT` 通过系统文件选择器（SAF）打开已有文档，返回可持久授权的 `content://` URI，是安卓推荐的文档访问方式，是跨应用的标准意图动作。

## 方向

发送方声明 MIME；系统文档界面返回 URI。

## 必需数据

`setType` 必需；`CATEGORY_OPENABLE`；API 19 起可用。

## 常用 extras

`EXTRA_ALLOW_MULTIPLE`、`EXTRA_MIME_TYPES`、`EXTRA_LOCAL_ONLY`。

## 典型调用

```kotlin
registerForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
    uri?.let {
        contentResolver.takePersistableUriPermission(
            it, Intent.FLAG_GRANT_READ_URI_PERMISSION
        )
    }
}.launch(arrayOf("application/pdf"))
```

持久化要同时带 `FLAG_GRANT_PERSISTABLE_URI_PERMISSION` 才能成功。

## 权限与导出

不需要存储权限；返回 URI 默认只有临时授权，跨重启必须持久化。

## 常见坑

- 用 File API 直接读 `content://`。
- 忘记持久化，重启后权限失效。
- 把 `DocumentFile` 当成 `File` 做随机写；云盘虚拟文档不支持 seek。

## 边界

SAF 给的是文档抽象，不保证本地路径、不保证大小可预知；需要目录级访问用 `ACTION_OPEN_DOCUMENT_TREE`。
