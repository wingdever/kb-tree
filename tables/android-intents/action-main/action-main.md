---
description: "The standard action that marks an app entry point launched from the launcher."
描述: "声明应用主入口的标准动作，桌面与启动器由此拉起应用。"
name: "Main Intent"
名称: "应用入口（ACTION_MAIN）"
---

# 应用入口（ACTION_MAIN）

`ACTION_MAIN` 是应用主入口的标准意图动作。声明了它的 Activity 会出现在桌面或应用列表里，点击即启动应用；它不携带业务参数，只负责把进程拉起来。

## 方向

接收方声明，启动器（Launcher）与系统发送；应用自身通常不主动发这个动作。

## 必需数据

没有 data，也没有 MIME。必须与 `CATEGORY_LAUNCHER`（桌面可见）或 `CATEGORY_DEFAULT` 组合才有意义；只有 MAIN 而没有 LAUNCHER 的组件不会出现在桌面。

## 常用 extras

没有标准 extra。桌面上的名称取 Activity 的 `android:label`，图标取 `android:icon`。

## 典型调用

```xml
<activity
    android:name=".MainActivity"
    android:exported="true">
    <intent-filter>
        <action android:name="android.intent.action.MAIN" />
        <category android:name="android.intent.category.LAUNCHER" />
    </intent-filter>
</activity>
```

`exported="true"` 是硬要求：外部启动器无法拉起未导出的组件。

## 权限与导出

不需要权限。组件必须导出；Android 12 起带 `intent-filter` 的组件必须显式写 `android:exported`。

## 常见坑

- 只写 MAIN 不写 LAUNCHER，装完没有图标。
- 多个 Activity 都声明 MAIN + LAUNCHER，桌面会出现多个入口。
- 改包名或重命名 Activity 后，用户桌面上的旧快捷方式失效。

## 边界

MAIN 只表示应用入口，不携带业务参数；带参数的跳转应使用自己的 scheme 配合 `ACTION_VIEW`，或使用深链。
