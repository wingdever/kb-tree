---
description: "Hand a query string to the browser for a web search."
描述: "把查询词交给浏览器做网络搜索。"
name: "Web Search Intent"
名称: "网络搜索（ACTION_WEB_SEARCH）"
---

# 网络搜索（ACTION_WEB_SEARCH）

`ACTION_WEB_SEARCH` 把查询词交给浏览器做网络搜索，是"用系统默认浏览器搜一下"的标准意图动作。

## 方向

发送方构造；浏览器接收。

## 必需数据

查询词放在 `SearchManager.QUERY`。

## 常用 extras

`SearchManager.QUERY`。

## 典型调用

```kotlin
startActivity(
    Intent(Intent.ACTION_WEB_SEARCH).apply {
    putExtra(SearchManager.QUERY, "android intent")
}
)
```

不要用 `ACTION_VIEW` 拼搜索 URL 来代替，两家浏览器的参数格式并不统一。

## 权限与导出

不需要权限。

## 常见坑

- 无浏览器设备直接失败。
- 不同浏览器对查询词处理不同。
- 把它当成打开指定网址，那是 `ACTION_VIEW`。

## 边界

结果页由浏览器决定，应用拿不到结果；需要可控搜索应调用自家搜索接口。
