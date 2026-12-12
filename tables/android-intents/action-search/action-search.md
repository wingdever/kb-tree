---
description: "The legacy in-app search action used with searchable configuration."
描述: "应用内搜索的历史入口动作，配合 searchable 配置使用。"
name: "Search Intent"
名称: "应用内搜索（ACTION_SEARCH）"
---

# 应用内搜索（ACTION_SEARCH）

`ACTION_SEARCH` 是应用内搜索的历史入口意图动作，配合 `searchable` 配置把查询词交给自己的搜索 Activity。

## 方向

系统搜索键或应用内入口发送；应用自己的搜索 Activity 接收。

## 必需数据

查询词放在 `SearchManager.QUERY`（字符串 `query`）；需要在清单里声明 searchable Activity 与搜索配置。

## 常用 extras

`SearchManager.QUERY`；可用 `APP_DATA` 附加上下文参数。

## 典型调用

```xml
<meta-data
    android:name="android.app.searchable"
    android:resource="@xml/searchable" />
<activity android:name=".SearchActivity" android:exported="true">
    <intent-filter>
        <action android:name="android.intent.action.SEARCH" />
    </intent-filter>
</activity>
```

现代应用基本改用 `SearchView` 或自带搜索框，此动作主要出现在旧代码里。

## 权限与导出

不需要权限。

## 常见坑

- 想用它做跨应用搜索，平台不支持。
- 缺少 searchable 配置时搜索键无反应。
- 把查询词放到自定义 extra，接收方读不到。

## 边界

只服务应用内搜索；需要唤起浏览器搜索用 `ACTION_WEB_SEARCH`。
