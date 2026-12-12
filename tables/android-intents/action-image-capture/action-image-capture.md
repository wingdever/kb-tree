---
description: "Ask a camera app to take a photo and write the result to a given location."
描述: "调用相机应用拍照，把结果写到指定位置。"
name: "Image Capture Intent"
名称: "拍照（ACTION_IMAGE_CAPTURE）"
---

# 拍照（ACTION_IMAGE_CAPTURE）

`ACTION_IMAGE_CAPTURE` 调用相机应用拍一张静态照片，把结果写到你指定的位置，是最轻量的拍照意图动作。

## 方向

发送方发起；相机应用拍摄并写文件。

## 必需数据

没有 data；用 `EXTRA_OUTPUT` 指定可写的 `content://` URI，否则可能只返回缩略图。

## 常用 extras

`EXTRA_OUTPUT`（输出 URI）。

## 典型调用

```kotlin
val output = FileProvider.getUriForFile(this, "$packageName.fileprovider", photoFile)
val intent = Intent(MediaStore.ACTION_IMAGE_CAPTURE).apply {
    putExtra(MediaStore.EXTRA_OUTPUT, output)
    addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION)
}
```

输出必须走 `FileProvider`，`file://` 路径在 Android 7 起不可用。

## 权限与导出

不需要 `CAMERA` 权限（拍照发生在相机应用内）；输出 URI 要授予写权限。

## 常见坑

- `resultCode` 是 `RESULT_CANCELED` 但文件已经写入。
- 没给 `EXTRA_OUTPUT` 只拿到缩略图。
- Android 11+ 需要 `<queries>` 声明才能查到相机应用。

## 边界

只覆盖"拍一张静态图"，不提供对焦、连拍与多摄控制；专业拍摄用 CameraX。
