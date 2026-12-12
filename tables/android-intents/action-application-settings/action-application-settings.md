---
description: "Open the corresponding system settings screen: ACTION_APPLICATION_SETTINGS."
描述: "打开系统设置里的应用列表。"
name: "Application Settings Intent"
名称: "应用列表设置（ACTION_APPLICATION_SETTINGS）"
---

# 应用列表设置（ACTION_APPLICATION_SETTINGS）

打开系统设置里的应用列表，适合让用户自己挑一个应用，是"把用户送到系统页面"的标准意图动作。

## 方向

发送方构造；系统设置应用接收。

## 必需数据

没有 data。

## 常用 extras

没有标准 extra。

## 典型调用

```kotlin
startActivity(Intent(Settings.ACTION_APPLICATION_SETTINGS))
```

列表中条目顺序随系统排序规则变化，不要按位置描述。

## 权限与导出

不需要权限。

## 常见坑

- 不同版本入口名称不同，用户不一定能找到目标应用。
- 用户可能顺手卸载别的应用，别在此页做自动化。

## 边界

面向"选择某个应用"的粗粒度场景；精确到本应用用应用详情页动作。
