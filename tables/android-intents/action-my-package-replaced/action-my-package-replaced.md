---
description: "Broadcast sent to the app itself after it is updated, used for migration and cache cleanup."
描述: "应用自身被更新后发给自己，用来做数据迁移与缓存清理。"
name: "My Package Replaced Intent"
名称: "本应用被更新（ACTION_MY_PACKAGE_REPLACED）"
---

# 本应用被更新（ACTION_MY_PACKAGE_REPLACED）

`ACTION_MY_PACKAGE_REPLACED` 在应用自身被更新后发给自己，是版本迁移与缓存清理的标准意图动作。

## 方向

系统发送给自己；静态注册接收器。

## 必需数据

在清单中声明接收器即可，不需要额外权限。

## 常用 extras

没有标准 extra；可用包的替换时间辅助判断。

## 典型调用

```xml
<receiver android:name=".UpgradeReceiver" android:exported="true">
    <intent-filter>
        <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />
    </intent-filter>
</receiver>
```

迁移逻辑必须幂等，冷启动路径也可能同时触发检查。

## 权限与导出

不需要权限。

## 常见坑

- 以为卸载重装也会触发，实际不会。
- 在接收器里做重活拖慢首次启动。
- 在接收器里弹界面，后台启动会被拦。

## 边界

只覆盖"版本更新"，不覆盖首次安装与卸载；迁移要在应用启动时再做一次兜底检查。
