---
description: "Open the corresponding system settings screen: ACTION_NFC_SETTINGS."
描述: "打开 NFC 设置页面。"
name: "Nfc Settings Intent"
名称: "NFC 设置（ACTION_NFC_SETTINGS）"
---

# NFC 设置（ACTION_NFC_SETTINGS）

打开 NFC 设置页面，用于引导用户开启 NFC，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

没有 data；需要设备支持 NFC。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(Intent(Settings.ACTION_NFC_SETTINGS))
```

无 NFC 硬件时该页可能被隐藏，跳转前先判断能力。

## 权限与导出

不需要权限。

## 常见坑

- 无 NFC 硬件的设备上页面可能不存在。
- NFC 关闭时读写标签会静默失败，先检查适配器状态。

## 边界

只做跳转；读写标签要用 NfcAdapter 与前台调度。
