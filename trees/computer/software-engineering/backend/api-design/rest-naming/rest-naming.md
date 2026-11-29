---
description: "Organizing predictable interfaces with resources, HTTP methods and status codes."
描述: "用资源、HTTP 方法与状态码组织可预测的接口。"
name: "RESTful API Naming"
名称: "RESTful 接口命名"
---

# RESTful 接口命名

## 定义

REST 是一种 API 架构风格，不是“用 JSON 发 HTTP 请求”的同义词。它的核心约束包括客户端-服务器分离、无状态、可缓存、统一接口与分层系统；按资源组织 URI、用 HTTP 方法表达动作，是统一接口最常见的落地方式。

## 资源命名

- 用名词表示资源，用复数表示集合：`/orders`、`/orders/{id}`、`/orders/{id}/items`。
- 用路径表达从属关系，不用查询参数硬塞层级：子资源挂在父资源下，跨资源过滤用查询参数。
- 用稳定标识，不用数据库自增 ID 当公共契约时要注意枚举与泄露；可用 UUID 或对外 ID。
- 少在路径里写动词。动作确实不是 CRUD 时，用子资源或明确的控制器端点，例如 `/orders/{id}/cancel`，并接受它不是纯 REST。
- 集合用分页、过滤、排序参数：`?status=paid&limit=20&cursor=...`；不要返回无上限全集。

## 方法与状态码

| 方法 | 语义 | 幂等 | 典型成功码 |
|---|---|---|---|
| `GET` | 读取资源 | 是 | `200`、`206`、`304` |
| `POST` | 新建子资源或执行动作 | 否 | `201` + `Location`、`202`、`204` |
| `PUT` | 全量替换已知 URI | 是 | `200`、`201`、`204` |
| `PATCH` | 部分更新 | 取决于补丁格式 | `200`、`204` |
| `DELETE` | 删除资源 | 是 | `204`、`202`、`404` |

`GET` 不应有副作用；`POST` 不天然幂等，重试要用幂等键。`PUT` 重复执行结果一致；`PATCH` 用 JSON Merge Patch 与 JSON Patch 的幂等性不同。`DELETE` 二次删除返回 `404` 还是 `204` 要在契约里统一。

常见错误码：`400` 参数错误、`401` 未认证、`403` 无权限、`404` 不存在、`409` 冲突、`412` 前置条件失败、`415` 媒体类型不支持、`422` 语义校验失败、`429` 限流、`500` 服务端错误、`503` 暂不可用。

## 常见错误

- 路径里堆动词：`/getOrder`、`/createOrder`，把 RPC 风格说成 REST。
- 用 `GET` 做删除或修改，破坏缓存与重试语义。
- 所有错误都返回 `200`，把失败塞进响应体，监控与网关无法按状态码处理。
- 返回裸数组、无分页、无稳定排序，客户端无法增量同步。
- 把内部枚举、数据库主键、异常堆栈直接暴露给外部。
- 版本策略只靠 URL 前缀，不定义字段兼容与弃用期。

## 参考资料

- RFC 9110, HTTP Semantics：https://www.rfc-editor.org/rfc/rfc9110
- Google API Design Guide：https://cloud.google.com/apis/design
- RFC 7396, JSON Merge Patch：https://www.rfc-editor.org/rfc/rfc7396
