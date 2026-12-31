---
description: "CodeBuddy Free: 100 credits per month plus 30 daily activity credits"
描述: "CodeBuddy 免费版：每月 100 积分，活跃日另送 30 积分"
name: "CodeBuddy Free"
名称: "CodeBuddy Free"
---

# CodeBuddy Free

腾讯云 CodeBuddy 的 Free 档是长期免费层，官方订阅文档给 100 积分/月，并在活动期按活跃日送 30 积分；新用户另送 250 积分。它与 WorkBuddy **共用同一账号积分池**，无需分别订阅。

> 本文引用核对截至 2026-11-29；CodeBuddy Free 涉及的价格、额度、模型名与 API 形态以所引官方页面为准。

## 免费额度

Free：100 积分/月；每日活跃奖励 30 积分（限时，活动日最多一次）；新用户注册 250 积分（14 天有效）；Pro 7 天试用 500 积分。中国定价页另显示“体验版每月 500 积分”，与订阅文档口径不完全一致，引用时要注明页面。CodeBuddy 与 WorkBuddy 共用同一积分池，不能相加。

## 接入方式

CodeBuddy 有 CLI、Agent SDK（TypeScript/Python）与 OpenAPI；Free 档可通过 SDK/CLI 登录态调用，是最适合自有 Agent 接入的 C 端 Coding Agent 之一。

## 限制与风险

Free 积分少，且基础/加赠积分当月有效；CodeBuddy 与 WorkBuddy 共用同一账号积分池，不能按同厂产品叠加；免费档模型走 Auto 路由；SDK/CLI 自动化是否消耗同一份额度要以条款为准；中国区与海外区定价不同。

## 适合谁

适合个人开发者做低频 Agent 调用与集成实验；生产应走 Pro/Team 或 TokenHub Coding Plan。

## 复查日期

2026-12-29（高波动，30 天复查）。

## 口径更正：共用积分池与每日签到

用户指出上文 Free 档「100 积分/月 + 30 积分/活跃日」容易误导：正确口径是 CodeBuddy 与 WorkBuddy 共用同一账号积分池，且国内版每日签到可获得 100 积分。经官方页面核验，应分版本表述：

- **国内版（workbuddy.cn / codebuddy.cn）**：体验版每月 500 积分；「Buddy 加油站」每日签到 +100 积分，连续签到第 7 天额外 +1,000 积分（以活动页为准），签到积分与套餐积分进入同一积分池，由 CodeBuddy 与 WorkBuddy 共用，不能按两个产品相加。
- **国际版（codebuddy.ai / workbuddy.ai）**：Free 为 100 积分/月 + 每日签到 25 积分/天（Pro 50 / Pro+ 100 / Ultra 200），自然月累计签到满 3、7、14 天另加 50、50、100 积分；签到积分仅当月有效、次月 1 日清零。官方《Subscription Policy》明确「每日签到已取代此前的限时每日活跃奖励（30 积分/天）」，因此上文「30 积分/活跃日」属旧活动口径，不再作为现行 Free 档描述。

引用 CodeBuddy 免费额度时应先标明国内版还是国际版，并按版本对应的签到档位计入同一积分池。
