---
description: "Let the user grant access to a whole directory subtree."
描述: "让用户选择一个目录，把整棵子树的访问权授予应用。"
name: "Open Document Tree Intent"
名称: "选择目录（ACTION_OPEN_DOCUMENT_TREE）"
---

# 选择目录（ACTION_OPEN_DOCUMENT_TREE）

`ACTION_OPEN_DOCUMENT_TREE` 让用户选择一个目录，把整棵子树的访问权授予应用，API 21 起可用，是跨应用的标准意图动作。

## 方向

发送方发起；系统文档界面返回目录 URI。

## 必需数据

没有必需 data 与 MIME；返回目录 URI。

## 常用 extras

`EXTRA_INITIAL_URI` 可指定起始位置（API 26+）。

## 典型调用

```kotlin
registerForActivityResult(ActivityResultContracts.OpenDocumentTree()) { uri ->
    uri?.let {
        contentResolver.takePersistableUriPermission(
            it, Intent.FLAG_GRANT_READ_URI_PERMISSION or
                Intent.FLAG_GRANT_WRITE_URI_PERMISSION
        )
    }
}.launch(null)
```

拿到目录后用 `DocumentFile.fromTreeUri` 或 `DocumentsContract` 遍历。

## 权限与导出

不需要存储权限；持久化后对整个子树有效，撤销用 `releasePersistableUriPermission`。

## 常见坑

- 试图用 `File` 遍历目录。
- 忘记持久授权，重启后目录不可访问。
- 在 Android 11+ 上访问 `Android/data`、`obb` 等受限目录会被拒绝。

## 边界

授权粒度是用户选中的子树，父目录与兄弟目录不可见；它不是全盘访问权限。
