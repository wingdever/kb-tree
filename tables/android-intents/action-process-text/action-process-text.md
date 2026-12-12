---
description: "Hand the user selected text to an app that can process it; the source of selection toolbar buttons."
描述: "把用户选中的文字交给能处理的应用，是选区工具栏按钮的来源。"
name: "Process Text Intent"
名称: "处理选中文本（ACTION_PROCESS_TEXT）"
---

# 处理选中文本（ACTION_PROCESS_TEXT）

`ACTION_PROCESS_TEXT` 把用户在任意应用里选中的文字交给能处理它的应用，是文本选区工具栏上"翻译、查词、搜索"按钮的来源。它是安卓 6.0 引入的标准意图动作。

## 方向

接收方注册处理器；发起文本选择的应用查询并渲染，用户点击后投递。

## 必需数据

接收方声明导出 Activity，`intent-filter` 的 action 为 `android.intent.action.PROCESS_TEXT`，`data` 的 `mimeType` 为 `text/plain`。

## 常用 extras

输入 `EXTRA_PROCESS_TEXT`（`CharSequence`）；`EXTRA_PROCESS_TEXT_READONLY` 表示选区只读、不允许回写；需要回写时把结果放回 `EXTRA_PROCESS_TEXT`。

## 典型调用

```xml
<activity
    android:name=".ProcessTextActivity"
    android:label="翻译"
    android:exported="true">
    <intent-filter>
        <action android:name="android.intent.action.PROCESS_TEXT" />
        <category android:name="android.intent.category.DEFAULT" />
        <data android:mimeType="text/plain" />
    </intent-filter>
</activity>
```

按钮文案来自 `android:label`，不是应用名；想改按钮名就改这里的标签。

## 权限与导出

不需要权限；Activity 必须导出；发起方需要在 `<queries>` 里声明该动作，Android 11 起才看得见注册者。

## 常见坑

- 以为注册了就一定出现，实际由发起方决定是否展示、是否收进更多菜单。
- 没有设置 result，用户处理完文本不会被回填。
- 宿主没有声明 `<queries>`，候选列表为空。

## 边界

只覆盖"对选中文本做一次处理"；官方 API 未提供全局默认处理器与排序配置（Intent 与 TextClassification 都没有这类入口），用户无法指定首选；常驻改写输入要用输入法，跨应用自动化要用无障碍服务。
