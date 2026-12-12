---
description: "Let the user pick content from any source and return a temporarily readable content URI."
描述: "让用户从任意来源挑一份内容，返回临时可读的 content URI。"
name: "Get Content Intent"
名称: "获取内容（ACTION_GET_CONTENT）"
---

# 获取内容（ACTION_GET_CONTENT）

`ACTION_GET_CONTENT` 让用户从任意来源挑一份内容交给应用，返回临时可读的 `content://` URI，是选取类意图动作里最常用的一条。

## 方向

发送方声明想要的 MIME；系统或文件选择器返回 URI。

## 必需数据

`setType` 必需；配合 `CATEGORY_OPENABLE` 才保证返回可打开的文件流。

## 常用 extras

`EXTRA_ALLOW_MULTIPLE`（多选）、`EXTRA_LOCAL_ONLY`（只要本地）、`EXTRA_MIME_TYPES`（多个类型）。

## 典型调用

```kotlin
registerForActivityResult(ActivityResultContracts.GetContent()) { uri ->
    uri?.let { contentResolver.openInputStream(it)?.use { stream -> /* 读取 */ } }
}.launch("image/*")
```

拿到的是 `content://`，必须用 `ContentResolver` 打开，不能当文件路径用。

## 权限与导出

不需要存储权限；返回 URI 只带临时读授权，进程重启后可能失效。

## 常见坑

- 以为拿到的是真实文件路径。
- 多选结果放在 `clipData` 而不是 `data`。
- 忘记处理用户取消，后续空指针。

## 边界

临时授权不适合长期保存；需要持久访问应改用 `ACTION_OPEN_DOCUMENT` 并调用 `takePersistableUriPermission`。
