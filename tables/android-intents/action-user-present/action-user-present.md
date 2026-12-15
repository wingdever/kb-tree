---
description: "Broadcast after the user unlocks the device; runtime registration is recommended."
描述: "用户解锁设备后广播，建议运行时注册。"
name: "User Present Intent"
名称: "用户解锁（ACTION_USER_PRESENT）"
---

# 用户解锁（ACTION_USER_PRESENT）

`ACTION_USER_PRESENT` 在用户解锁设备后广播，常用于恢复提醒与刷新会话状态，是跨应用的标准意图动作。

## 方向

系统发送；建议运行时注册接收器。

## 必需数据

运行时注册最可靠；manifest 注册在部分版本与厂商 ROM 上不稳定。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
val filter = IntentFilter(Intent.ACTION_USER_PRESENT)
registerReceiver(unlockReceiver, filter)
```

不要把它当身份认证信号，它只说明设备被解锁。

## 权限与导出

不需要权限。

## 常见坑

- 把解锁广播当作身份认证。
- 锁屏方式变化不会通知。
- 后台限制下广播延迟到达。

## 边界

只表示设备被解锁，不代表是机主本人操作；敏感操作仍要生物识别或密码确认。
