---
description: "Place a call directly, requiring the runtime call permission."
描述: "直接拨出电话，需要运行时通话权限与用户授权。"
name: "Call Intent"
名称: "直接拨号（ACTION_CALL）"
---

# 直接拨号（ACTION_CALL）

`ACTION_CALL` 直接拨出电话，是需要运行时权限的强动作，通常在"一键联系"场景使用，是跨应用的标准意图动作。

## 方向

发送方构造 `tel:` URI；系统拨号组件执行。

## 必需数据

data 为 `tel:` URI；必须持有 `CALL_PHONE`。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
if (ContextCompat.checkSelfPermission(this, Manifest.permission.CALL_PHONE)
        == PackageManager.PERMISSION_GRANTED) {
    startActivity(Intent(Intent.ACTION_CALL, Uri.parse("tel:${Uri.encode(number)}")))
}
```

没有权限时抛 `SecurityException`，调用前必须检查。

## 权限与导出

`CALL_PHONE` 运行时权限；Google Play 对通话权限与默认拨号角色有额外政策限制。

## 常见坑

- 没有权限直接调用导致崩溃。
- 无拨号应用的设备上失败。
- 在非默认拨号应用中行为不一致。

## 边界

不适合"让用户确认后再拨"的场景，那种应使用 `ACTION_DIAL`；紧急号码行为受系统限制。
