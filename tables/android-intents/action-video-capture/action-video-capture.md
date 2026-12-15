---
description: "Ask a camera app to record video with optional quality, duration and size limits."
描述: "调用相机应用录制视频，可请求质量、时长与大小上限。"
name: "Video Capture Intent"
名称: "录像（ACTION_VIDEO_CAPTURE）"
---

# 录像（ACTION_VIDEO_CAPTURE）

`ACTION_VIDEO_CAPTURE` 调用相机应用录制视频，可以请求质量档位、时长与文件大小上限，是跨应用的标准意图动作。

## 方向

发送方发起；相机应用录制并写文件。

## 必需数据

`EXTRA_OUTPUT` 指定输出 URI；不给则可能只返回一段低质量视频的 URI。

## 常用 extras

`EXTRA_OUTPUT`、`EXTRA_VIDEO_QUALITY`（0/1）、`EXTRA_DURATION_LIMIT`（秒）、`EXTRA_SIZE_LIMIT`（字节）。

## 典型调用

```kotlin
val intent = Intent(MediaStore.ACTION_VIDEO_CAPTURE).apply {
    putExtra(MediaStore.EXTRA_OUTPUT, outputUri)
    putExtra(MediaStore.EXTRA_VIDEO_QUALITY, 1)
    putExtra(MediaStore.EXTRA_DURATION_LIMIT, 30)
}
```

限制只是请求，是否遵守由相机应用决定。

## 权限与导出

不需要 `CAMERA` 权限；输出 URI 要授予写权限；录音在相机应用侧处理。

## 常见坑

- 时长限制不被遵守，录出超长文件。
- 大文件写入失败时仍返回成功。
- 部分设备不支持高质量档位。

## 边界

适合"录一段交给用户"的轻量场景；需要预览、分段与码率控制应使用 CameraX 或 MediaRecorder。
