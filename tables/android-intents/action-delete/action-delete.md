---
description: "Request uninstalling a package, with a system confirmation dialog."
描述: "请求卸载指定包，系统会弹出确认对话框。"
name: "Delete Intent"
名称: "卸载应用（ACTION_DELETE）"
---

# 卸载应用（ACTION_DELETE）

`ACTION_DELETE` 请求卸载指定包，系统会弹出确认对话框，是应用内"卸载"入口的标准意图动作。

## 方向

发送方指定包；系统包安装器接收。

## 必需数据

data 必须是 `package:` 形式的 URI，写目标包名。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(
    Intent(Intent.ACTION_DELETE, Uri.parse("package:$targetPackage"))
)
```

卸载自己会导致当前进程被杀，只能作为"退出并卸载"的显式动作。

## 权限与导出

不需要权限；只能卸载当前用户有权卸载的应用，系统应用会失败。

## 常见坑

- 卸载自己后进程被终止，后续代码不会执行。
- 没有可靠的结果回调。
- 目标包不存在时提示失败。

## 边界

面向"让用户卸载"的场景；批量设备管理用 DevicePolicyManager 或企业通道。
