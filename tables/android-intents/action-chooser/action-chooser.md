---
description: "The action used by the system chooser, built by createChooser so the user picks a target app."
描述: "系统选择器自身使用的动作，由 createChooser 构造，用来让用户挑目标应用。"
name: "Chooser Intent"
名称: "系统选择器（ACTION_CHOOSER）"
---

# 系统选择器（ACTION_CHOOSER）

`ACTION_CHOOSER` 是系统选择器自身使用的意图动作，由 `Intent.createChooser` 构造：它把一组候选应用摆给用户挑选，再把选择结果转给真正的目标。

## 方向

系统与选择器使用；应用通过 `createChooser` 间接构造，不应自己声明过滤器。

## 必需数据

必须通过 `EXTRA_INTENT` 带上真正要执行的目标意图；只发一个空的 CHOOSER 没有意义。

## 常用 extras

`EXTRA_INTENT`（目标意图）、`EXTRA_TITLE`（标题）、`EXTRA_INITIAL_INTENTS`（置顶候选）。

## 典型调用

```kotlin
startActivity(
    Intent.createChooser(sendIntent, "分享到")
)
```

`createChooser` 会转发目标意图上的 URI 授权标记，但仍建议在目标意图上显式授予读权限。

## 权限与导出

不需要权限；置顶候选必须是真实导出的组件，否则点击后失败。

## 常见坑

- 给 CHOOSER 写 `intent-filter`，它永远不该被应用声明。
- 以为经过选择器就保证用户完成操作。
- 依赖自定义标题在 Android 10+ 分享面板上的展示效果。

## 边界

选择器只解决"选谁"，不解决"对方是否处理成功"；要固定默认应用，只能通过系统角色设置，而不是选择器。
