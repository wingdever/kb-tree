---
description: "Let the user choose a location and name for a new document and return its content URI."
描述: "让用户指定位置与文件名新建文档，返回新文档的 content URI。"
name: "Create Document Intent"
名称: "新建文档（ACTION_CREATE_DOCUMENT）"
---

# 新建文档（ACTION_CREATE_DOCUMENT）

`ACTION_CREATE_DOCUMENT` 让用户指定位置与文件名新建一份文档，返回新文档的 `content://` URI，适合导出与另存为，是跨应用的标准意图动作。

## 方向

发送方声明 MIME 与默认名称；系统文档界面创建并返回 URI。

## 必需数据

`setType` 必需；`CATEGORY_OPENABLE`；建议必给 `EXTRA_TITLE`。

## 常用 extras

`EXTRA_TITLE`（默认文件名）。

## 典型调用

```kotlin
val intent = Intent(Intent.ACTION_CREATE_DOCUMENT).apply {
    type = "text/plain"
    putExtra(Intent.EXTRA_TITLE, "导出.txt")
    addCategory(Intent.CATEGORY_OPENABLE)
}
startActivityForResult(intent, REQ_CREATE)
```

返回的 URI 可直接写入，但写权限同样需要持久化才能跨重启。

## 权限与导出

不需要存储权限；写权限是临时授权，长期使用要 `takePersistableUriPermission`。

## 常见坑

- 用户可以把文件名与扩展名改成任意值。
- 同名文件会被系统自动加序号，代码不能假设文件名。
- 覆盖已存在文件前要 truncate，否则可能残留旧内容。

## 边界

只负责创建与返回句柄，不负责目录结构与命名规范；批量导出应自己组织清单。
