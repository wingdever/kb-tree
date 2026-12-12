---
description: "Request the system installer to install an APK with user confirmation."
描述: "请求系统安装器安装一个 APK，由用户确认。"
name: "Install Package Intent"
名称: "安装应用（ACTION_INSTALL_PACKAGE）"
---

# 安装应用（ACTION_INSTALL_PACKAGE）

`ACTION_INSTALL_PACKAGE` 请求安装一个 APK，由系统安装器接管确认流程，是应用内更新的传统意图动作。

## 方向

发送方构造 APK 的 URI；系统安装器接收。

## 必需数据

data 为 APK 的 `content://` URI，type 为 `application/vnd.android.package-archive`。

## 常用 extras

可用 `EXTRA_NOT_UNKNOWN_SOURCE`、`EXTRA_RETURN_RESULT`，但系统不保证全部生效。

## 典型调用

```kotlin
val apkUri = FileProvider.getUriForFile(this, "$packageName.fileprovider", apkFile)
val intent = Intent(Intent.ACTION_INSTALL_PACKAGE).apply {
    data = apkUri
    putExtra(Intent.EXTRA_RETURN_RESULT, true)
    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
}
```

APK 必须通过 `FileProvider` 暴露，`file://` 会被拒绝。

## 权限与导出

需要 `REQUEST_INSTALL_PACKAGES`（Android 8.0+）；用户还要为来源应用开启"安装未知应用"。

## 常见坑

- 用 `file://` 传 APK 直接失败。
- 忘记申请安装权限，表现为静默失败。
- 把安装结果当成同步返回。

## 边界

只发起安装，不保证用户确认；企业分发与自更新用 PackageInstaller 会话更可控。
