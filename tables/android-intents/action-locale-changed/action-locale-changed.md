---
description: "Broadcast sent when the system locale changes, used to refresh resources."
描述: "系统语言或地区变化时广播，应用据此刷新资源。"
name: "Locale Changed Intent"
名称: "语言与地区变化（ACTION_LOCALE_CHANGED）"
---

# 语言与地区变化（ACTION_LOCALE_CHANGED）

`ACTION_LOCALE_CHANGED` 在系统语言或地区变化时广播，应用据此刷新资源与缓存，是跨应用的标准意图动作。

## 方向

系统发送；应用静态或运行时注册。

## 必需数据

静态注册即可；该广播属于隐式广播限制的豁免项。

## 常用 extras

没有标准 extra。

## 典型调用

```xml
<receiver android:name=".LocaleReceiver" android:exported="false">
    <intent-filter>
        <action android:name="android.intent.action.LOCALE_CHANGED" />
    </intent-filter>
</receiver>
```

只刷新缓存通常不够，界面资源需要重建 Activity 或重新取配置。

## 权限与导出

不需要权限。

## 常见坑

- 只在接收器里清缓存，界面仍是旧语言。
- 把语言与地区混为一谈。
- 应用内语言切换不会触发这个系统广播。

## 边界

只通知系统语言变化；应用内语言切换走 per-app language 或 AppCompatDelegate。
