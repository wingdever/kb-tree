---
description: "40 Android standard intents as contract cards: direction, required data, extras, permissions and pitfalls"
描述: "40 个安卓标准意图的契约卡：方向、必需数据、extras、权限与常见坑"
name: "Android Standard Intents"
名称: "安卓标准意图"
---

# 安卓标准意图

标准意图是安卓跨应用互操作的最小公共语言：每个动作都约定了一套"发送方要给什么、接收方要做什么、失败长什么样"。本表按动作逐条收录契约，用于查证"这个动作到底该怎么用、会在哪里坏"。

## 收录口径

- 只收 `Intent` 与 `Settings` 里公开、可跨应用调用的 `ACTION_*` 常量；不含隐藏动作、厂商私有动作与纯应用内广播。
- 以 Android 官方 API 参考为准，按 2026 年 12 月的常量为基线；新增或废弃动作以官方文档的弃用说明为准，不按博客补。
- 一个动作一张卡，同一动作不按用途重复收录；跨组的动作按主要调用方归组。
- 权限、包可见性与后台限制随版本变化，卡片只写"稳定契约"与"已知边界"，不承诺具体版本行为。

## 分组清单

| 动作 | 组 | 一句话 |
|---|---|---|
| `ACTION_MAIN` | 启动与展示 | 应用主入口，桌面由此拉起应用 |
| `ACTION_VIEW` | 启动与展示 | 用最合适的应用展示一个 URI |
| `ACTION_EDIT` | 启动与展示 | 打开可编辑视图修改既有内容 |
| `ACTION_CHOOSER` | 启动与展示 | 系统选择器，由 createChooser 构造 |
| `ACTION_SEND` | 分享与接收 | 把一段文本或一个文件交给别的应用 |
| `ACTION_SEND_MULTIPLE` | 分享与接收 | 一次分享多个内容项 |
| `ACTION_PICK` | 选取与创建 | 从提供方已有条目里选一条 |
| `ACTION_GET_CONTENT` | 选取与创建 | 从任意来源取一份内容，临时授权 |
| `ACTION_OPEN_DOCUMENT` | 选取与创建 | 通过系统文件选择器打开文档，可持久授权 |
| `ACTION_CREATE_DOCUMENT` | 选取与创建 | 指定位置与文件名新建文档 |
| `ACTION_OPEN_DOCUMENT_TREE` | 选取与创建 | 选择一个目录并授权整棵子树 |
| `ACTION_DIAL` | 通信与检索 | 打开拨号盘并预填号码 |
| `ACTION_CALL` | 通信与检索 | 直接拨出电话，需要通话权限 |
| `ACTION_SENDTO` | 通信与检索 | 按 mailto、smsto 等 scheme 发送 |
| `ACTION_INSERT` | 通信与检索 | 在联系人、日历里新建记录 |
| `ACTION_SEARCH` | 通信与检索 | 应用内搜索的历史入口 |
| `ACTION_WEB_SEARCH` | 通信与检索 | 交给浏览器做网络搜索 |
| `ACTION_IMAGE_CAPTURE` | 采集 | 调用相机拍一张静态照片 |
| `ACTION_VIDEO_CAPTURE` | 采集 | 调用相机录一段视频 |
| `ACTION_PROCESS_TEXT` | 文本与助手 | 把选中文字交给能处理的应用 |
| `ACTION_ASSIST` | 文本与助手 | 唤起系统设定的助理 |
| `ACTION_VOICE_COMMAND` | 文本与助手 | 请求语音命令界面 |
| `ACTION_SETTINGS` | 系统设置 | 打开系统设置首页 |
| `ACTION_APPLICATION_DETAILS_SETTINGS` | 系统设置 | 跳到指定包的应用详情页 |
| `ACTION_APPLICATION_SETTINGS` | 系统设置 | 打开应用列表设置 |
| `ACTION_ACCESSIBILITY_SETTINGS` | 系统设置 | 打开无障碍设置 |
| `ACTION_LOCATION_SOURCE_SETTINGS` | 系统设置 | 打开定位开关页面 |
| `ACTION_NFC_SETTINGS` | 系统设置 | 打开 NFC 设置页面 |
| `ACTION_PRIVACY_SETTINGS` | 系统设置 | 打开隐私设置页面 |
| `ACTION_SECURITY_SETTINGS` | 系统设置 | 打开安全设置页面 |
| `ACTION_WIRELESS_SETTINGS` | 系统设置 | 打开无线与网络设置页面 |
| `ACTION_BOOT_COMPLETED` | 系统事件 | 开机完成后广播 |
| `ACTION_MY_PACKAGE_REPLACED` | 系统事件 | 应用自身更新后发给自己 |
| `ACTION_LOCALE_CHANGED` | 系统事件 | 系统语言或地区变化时广播 |
| `ACTION_SCREEN_ON` | 系统事件 | 屏幕点亮，只能运行时注册 |
| `ACTION_USER_PRESENT` | 系统事件 | 用户解锁设备后广播 |
| `ACTION_INSTALL_PACKAGE` | 安装与授权 | 请求系统安装器安装 APK |
| `ACTION_DELETE` | 安装与授权 | 请求卸载指定包 |
| `ACTION_MANAGE_OVERLAY_PERMISSION` | 安装与授权 | 跳到悬浮窗权限页 |
| `ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` | 安装与授权 | 请求加入电池优化白名单 |

## 怎么读卡片

每张卡固定七节，按顺序回答同一组问题：**方向**（谁发谁收）、**必需数据**（不给我就匹配不到）、**常用 extras**（携带什么、返回什么）、**典型调用**（最短可用代码）、**权限与导出**（谁能调用、需要什么授权）、**常见坑**（真实失败模式）、**边界**（这个动作不负责什么）。

比较两个动作时先看"必需数据"和"权限与导出"两节：它们决定了这两个动作能不能互换。`ACTION_GET_CONTENT` 与 `ACTION_OPEN_DOCUMENT` 的差别不在取文件，而在授权能否持久。

## 边界

卡片只写动作自身的契约，不重复意图解析、过滤器匹配、包可见性与安全边界的通用规则——那些属于意图机制本身。同一个动作在不同应用、不同厂商 ROM 上的实现质量差异很大，卡片描述的是平台契约，不是具体应用的行为承诺。

标准动作也不是接口规范：能匹配到处理器，只说明有人声明了它，不说明它能正确处理你的数据。

## 一句话主线

**先看必需数据判断能不能匹配，再看权限与导出判断谁能调用，最后看常见坑判断值不值得用；标准动作是公共语言，不是质量保证。**
