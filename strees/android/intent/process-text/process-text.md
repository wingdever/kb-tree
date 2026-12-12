---
description: "ACTION_PROCESS_TEXT: how text selection toolbar buttons are registered, named, ordered and why there is no global default"
描述: "文本处理意图：选区工具栏按钮如何注册、命名、排序，以及为什么没有全局默认"
name: "Text Selection Actions"
名称: "文本选区动作"
---

# 文本选区动作（ACTION_PROCESS_TEXT）

选中一段文字后出现的"翻译 / 查词 / 搜索 / 分享"按钮，是应用通过 `android.intent.action.PROCESS_TEXT` 主动注册的能力。系统与发起应用把这些注册者收集起来，渲染成工具栏按钮；点一下，选中的文字就作为 extra 传给对方的 Activity。

它解决的是"让任意应用往文本选择工具栏里加动作"，而不是"指定一个默认词典"。

## 契约

接收方需要两件事同时成立：

- 在清单里声明一个导出的 Activity，`intent-filter` 的 action 为 `android.intent.action.PROCESS_TEXT`，`data` 的 `mimeType` 为 `text/plain`；
- 这个 Activity 自己处理 `EXTRA_PROCESS_TEXT`，并在需要回写时把结果放回同名 extra。

按钮上显示的文字来自该 Activity 的 `android:label`，不是应用名，也不是动作名。改标签等于改按钮文案。

## 按钮从哪来

工具栏不是系统统一绘制的固定控件，而是由**发起文本选择的应用**收集候选后渲染：

1. 宿主查询能处理 `PROCESS_TEXT` 的 Activity；
2. 按自己的策略决定显示几个、哪些收进更多菜单；
3. 用户点击后由宿主构造意图并启动目标。

Android 11 起，宿主还需要在 `<queries>` 里声明该动作，才看得见其他应用注册的处理器。所以"我注册了但没出现"至少有三种原因：宿主没声明查询、宿主选择不展示、组件未导出。

## 为什么没有默认与排序

- **它不是角色**：系统设置里的"默认应用"只覆盖浏览器、短信、拨号、桌面这类有唯一归属的角色；文本处理是每次调用都列候选的动作。
- **没有全局注册表**：平台不维护"文本处理应用的优先级列表"，也就没有可供用户调整顺序的对象。
- **顺序由宿主实现**：折叠规则、按钮顺序、是否显示图标都取决于发起应用；规范没有定义排序，不同应用、不同厂商显示不同是正常结果。

因此现实里能改变结果的只有三条路：在发起应用内找它的偏好设置、改用分享通道、或者卸载/禁用竞争的处理器。

## 与分享的区别

`ACTION_SEND` 与 `PROCESS_TEXT` 都能把文本交给别的应用，但交互模型不同：

| 通道 | 谁决定界面 | 是否容易记住选择 |
|---|---|---|
| PROCESS_TEXT | 发起应用渲染按钮或更多菜单 | 不提供"始终使用" |
| ACTION_SEND | 系统分享面板或选择器 | 部分版本可按目标记忆 |

想少点一次，用工具栏上直接可见的分享入口，通常比展开更多菜单更省事。

## 验证方法

```bash
adb shell cmd package query-activities -a android.intent.action.PROCESS_TEXT -t text/plain
adb shell am start -a android.intent.action.PROCESS_TEXT --es android.intent.extra.PROCESS_TEXT "测试" -t text/plain
```

第一条看当前设备上真正注册了该动作的组件，第二条手测投递与回写行为。

## 边界

文本处理动作只覆盖"对选中文字做一次处理"：官方 API 没有提供全局默认与顺序配置，也不保证回写，更不能常驻。需要持续改写输入内容的场景属于输入法，需要跨应用自动化属于无障碍服务，两者都是另一套授权模型。

## 一句话主线

**按钮是注册出来的，不是系统给的；名字来自接收方的标签，去留与顺序由发起应用决定，平台只负责把候选解析出来。**
