---
description: "Pick one existing item from a content provider collection."
描述: "从内容提供方已有的条目中选一条，data 指向集合 URI。"
name: "Pick Intent"
名称: "从集合中选取（ACTION_PICK）"
---

# 从集合中选取（ACTION_PICK）

`ACTION_PICK` 从某个内容提供方已有的条目里选一条，是最早的选取类意图动作。

## 方向

发送方指定集合 URI；接收方（通常是系统提供方界面）返回选中条目。

## 必需数据

data 必须是提供方目录 URI（如 `ContactsContract.Contacts.CONTENT_URI`）；MIME 可选。

## 常用 extras

没有标准必需 extra；返回的 data 是选中条目的 URI，取消时 `resultCode` 为 `RESULT_CANCELED`。

## 典型调用

```kotlin
registerForActivityResult(ActivityResultContracts.PickContact()) { uri ->
    // uri 为 null 表示用户取消
}.launch(null)
```

现代写法用 ActivityResultContracts，本质仍是这个动作。

## 权限与导出

读取联系人等数据需要对应读权限（如 `READ_CONTACTS`）；没有权限时提供方可能直接拒绝。

## 常见坑

- 用 PICK 去选文件，应该改用 `GET_CONTENT` 或 `OPEN_DOCUMENT`。
- 提供方不存在时抛 `ActivityNotFoundException`。
- 把返回 null 当成出错，其实是用户取消。

## 边界

只能选已有条目，不能新建；具体提供方行为差异大，跨厂商不保证一致。
