---
description: "A UI toolkit for multi-platform interfaces using Dart and declarative widgets."
描述: "用 Dart 与声明式 Widget 构建多平台界面的 UI 工具包。"
name: "Flutter"
名称: "Flutter"
---

# Flutter

## 定义

Flutter 是 Google 的跨平台前端 UI 工具包：用 Dart 编写界面与逻辑，由框架把 Widget 树渲染到 Android、iOS、Web、Windows、macOS、Linux 等目标。它不只做“界面绘制”，还包含布局、手势、动画、主题、无障碍与平台通道。

## Widget 与渲染

Flutter 的界面是声明式的 Widget 树：Widget 是不可变配置，Element 是树中的运行时实例，RenderObject 负责布局与绘制。状态变化时重建的是配置树，框架再增量更新渲染对象；不是每次重建都重绘整屏。

`build` 方法应只做配置，不做耗时 I/O；把网络、数据库与复杂计算放到异步任务或 isolate。热重载保留应用状态、注入新代码，适合迭代 UI；热重启清空状态，适合验证初始化逻辑。

## 平台与发布

Flutter 通过平台通道调用原生 API；插件由 Dart 侧接口与原生实现组成。发布 Android 用 AAB/APK，iOS 用 IPA，Web 用静态资源，桌面用对应平台打包格式。AOT 编译用于发布，JIT/解释用于开发调试。

## 边界

跨平台不等于“完全一致”：滚动、文本输入、权限、后台任务、推送与无障碍仍要按平台适配。插件维护状态、原生 SDK 版本与商店政策会直接影响可用性；Web 端的首屏体积、字体与 Canvas/HTML 渲染模式也需要单独评估。

## 参考资料

- Flutter 官方文档：https://docs.flutter.dev/
- Flutter 架构概览：https://docs.flutter.dev/resources/architectural-overview
