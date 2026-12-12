---
description: "Open the dialer with a prefilled number and let the user decide whether to call."
描述: "打开拨号盘并预填号码，由用户决定是否拨出。"
name: "Dial Intent"
名称: "打开拨号盘（ACTION_DIAL）"
---

# 打开拨号盘（ACTION_DIAL）

`ACTION_DIAL` 打开拨号盘并预填号码，由用户决定是否拨出，是最安全也最通用的电话入口意图动作。

## 方向

发送方构造 `tel:` URI；拨号应用接收。

## 必需数据

data 为 `tel:` URI；号码要做 `Uri.encode`。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(
    Intent(Intent.ACTION_DIAL, Uri.parse("tel:${Uri.encode(number)}"))
)
```

`+`、`#`、`*` 不编码会被截断，USSD 码尤其明显。

## 权限与导出

不需要任何权限。

## 常见坑

- 号码未编码导致截断。
- 平板等设备可能没有拨号应用。
- 把 DIAL 当成直接拨号，用户还需要再按一次。

## 边界

只预填不拨出；要直接拨号用 `ACTION_CALL`，那需要权限且受商店政策限制。
