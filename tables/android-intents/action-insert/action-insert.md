---
description: "Create a new record in a content provider such as contacts or calendar with prefilled fields."
描述: "在联系人、日历等提供方里新建一条记录并预填字段。"
name: "Insert Intent"
名称: "插入记录（ACTION_INSERT）"
---

# 插入记录（ACTION_INSERT）

`ACTION_INSERT` 请求在某个内容提供方里新建一条记录，把预填字段带过去，常见于"添加联系人"和"新建日程"，是跨应用的标准意图动作。

## 方向

发送方指定提供方集合 URI；提供方界面接收。

## 必需数据

data 指向提供方集合 URI，MIME 用该提供方定义的条目类型（如 `ContactsContract.Contacts.CONTENT_TYPE`）。

## 常用 extras

联系人用 `EXTRA_EMAIL`、`EXTRA_PHONE_NUMBER`、`EXTRA_POSTAL_ADDRESS` 等；日历用 `CalendarContract` 的 `EXTRA_EVENT_*` 系列。

## 典型调用

```kotlin
val intent = Intent(Intent.ACTION_INSERT).apply {
    data = ContactsContract.Contacts.CONTENT_URI
    type = ContactsContract.Contacts.CONTENT_TYPE
    putExtra(ContactsContract.Intents.Insert.PHONE, number)
}
```

字段名来自各提供方自己的契约，不同提供方之间不通用。

## 权限与导出

通常不需要写权限，写入发生在提供方应用内；读取结果需要相应读权限。

## 常见坑

- 把联系人字段名用到日历上。
- 用户取消后仍以为已创建。
- 返回的新记录 URI 可能为空。

## 边界

只负责"带着草稿打开新建界面"，不保证字段全部被接受；批量导入应直接写 provider。
