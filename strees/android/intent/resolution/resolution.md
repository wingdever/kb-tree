---
description: "How Android resolves implicit intents: filter matching, priorities, default app roles, chooser and package visibility"
描述: "安卓隐式意图如何被解析：过滤器匹配、优先级、默认应用角色、选择器与包可见性"
name: "Intent Resolution"
名称: "意图解析"
---

# 意图解析

解析是"把一条隐式请求变成具体组件"的过程。它分三步：先用 `intent-filter` 做匹配得到候选集，再按优先级与用户设定收敛，最后交给宿主决定怎么呈现——直接投递、弹选择器，或者铺成界面元素。

## 匹配三要素

- **动作**：意图的 action 必须出现在过滤器的 `<action>` 里；自定义动作要带包名前缀，避免与系统动作撞名。
- **类别**：意图携带的每个 category 都必须在过滤器里声明；`CATEGORY_DEFAULT` 是隐式启动 Activity 的隐含要求。
- **数据**：URI 的 scheme、host、path 与 MIME 需要与 `<data>` 兼容；同时给 URI 和 type 时，两者都要匹配。

匹配失败不必然抛异常：`resolveActivity` 返回 null、`queryIntentActivities` 返回空列表、`startActivity` 抛 `ActivityNotFoundException`，是同一事实的三种表现。

## 优先级与默认应用

过滤器可以声明 `android:priority`，它只在同类候选之间影响排序，且对普通应用有上限，不能用来"抢占"系统行为。真正决定"总是用某个应用"的是**角色**：浏览器、短信、拨号、桌面这类由用户在系统设置里指定的默认应用，系统为角色维护唯一归属。

角色与按次分发的动作是两种机制：角色有全局唯一默认，动作没有。系统不会为 `PROCESS_TEXT`、`SEND` 这类动作维护"默认处理者"，用户在设置里也找不到对应项。

## 选择器

当多个候选都可能时，宿主可以：

- 直接投递，由系统弹出候选列表；
- 用 `Intent.createChooser` 明确要求选择器，并可置顶候选、改标题；
- 自己查询候选并渲染成自定义界面，例如文本选区的浮动工具栏。

第三种方式下，顺序、折叠与命名完全由宿主决定，系统不提供配置入口。这就是"同一台设备上不同应用里同样的功能按钮顺序不同"的原因。

## 包可见性

Android 11 起，应用默认只能看到自己与被显式声明的包。要在 `queryIntentActivities` 或选择器里看到其他应用的处理能力，需要在清单的 `<queries>` 里声明对应的 action 与 mimeType。看不到不等于不存在：注册了处理器的应用可能因为宿主没有声明查询而完全不出现。

## 验证方法

用系统命令直接问系统，而不是猜：

```bash
adb shell cmd package query-activities -a android.intent.action.PROCESS_TEXT -t text/plain
adb shell dumpsys package queries
adb shell am start -a android.intent.action.VIEW -d https://example.com
```

第一条列出真正会被解析到的组件，第二条看当前应用的可见性声明，第三条手测投递与失败行为。

## 边界

解析规则只回答"谁会收到"，不回答"收到后做得好不好"；也不保证跨版本稳定——过滤器匹配细节、包可见性、后台启动限制都随版本变化。厂商定制会改变选择器外观与默认角色清单，但不会改变"动作没有全局默认"这一层。

## 一句话主线

**动作、类别、数据三者匹配得到候选，角色决定唯一默认，宿主决定怎么呈现；包可见性决定你看不看得到候选，而顺序从来没有规范。**
