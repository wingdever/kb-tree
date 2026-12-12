---
description: "Broadcast sent after the device finishes booting, used to restore scheduled work."
描述: "系统开机完成后发出的广播，应用用它恢复周期任务与提醒。"
name: "Boot Completed Intent"
名称: "开机完成（ACTION_BOOT_COMPLETED）"
---

# 开机完成（ACTION_BOOT_COMPLETED）

`ACTION_BOOT_COMPLETED` 是系统开机完成后发出的广播，应用用它恢复周期任务、提醒与缓存，是最常用的系统事件意图动作之一。

## 方向

系统发送；应用静态注册接收器。

## 必需数据

在清单中声明接收器，并申请 `RECEIVE_BOOT_COMPLETED` 权限。

## 常用 extras

没有标准 extra。

## 典型调用

```xml
<receiver
    android:name=".BootReceiver"
    android:exported="true"
    android:permission="android.permission.RECEIVE_BOOT_COMPLETED">
    <intent-filter>
        <action android:name="android.intent.action.BOOT_COMPLETED" />
    </intent-filter>
</receiver>
```

接收器里只做轻量登记，重活交给 WorkManager 排程。

## 权限与导出

需要 `RECEIVE_BOOT_COMPLETED`；该广播属于隐式广播限制的豁免项，manifest 注册仍可收到。

## 常见坑

- 在接收器里直接启动 Activity，Android 10+ 后台启动受限。
- 在 `onReceive` 里跑长任务导致 ANR。
- 用户"强行停止"应用后不再收到，直到手动打开。

## 边界

只表示系统启动完成，不保证应用能立刻在前台运行；定时任务应交给 WorkManager。
