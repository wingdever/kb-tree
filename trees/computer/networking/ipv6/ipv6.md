---
description: "128-bit addressing, prefixes, SLAAC, NDP and dual-stack transition."
描述: "128 位地址、前缀、SLAAC、NDP 与双栈过渡。"
name: "IPv6"
名称: "IPv6"
---

# IPv6

## 定义

IPv6 是网络中用来替代 IPv4 的 128 位地址协议，解决地址耗尽，并把首部简化、把校验和与分片等职责下放。地址写成八组十六进制，用冒号分隔；连续零可压缩为 `::`，但一个地址只能出现一次 `::`。

## 地址与前缀

- **全球单播**：`2000::/3`，可路由到公网；具体分配由 RIR 管理。
- **链路本地**：`fe80::/10`，只在本链路有效，常用于邻居发现与无默认路由时的本地通信。
- **唯一本地**：`fc00::/7`，类似私有地址，不用于公网路由。
- **组播**：`ff00::/8`，替代 IPv4 广播；IPv6 没有广播地址。
- **环回**：`::1/128`；未指定地址 `::`。

前缀长度用 `/n` 表示；子网划分按前缀，不靠子网掩码。接口通常同时拥有链路本地地址与全球单播地址。

## 自动配置与邻居发现

**SLAAC**（无状态地址自动配置）让主机根据路由器通告的前缀 + 接口标识生成地址；**DHCPv6** 可提供有状态地址与 DNS 等信息。**NDP** 用 ICMPv6 完成路由器发现、邻居 solicitation/advertisement、重复地址检测与重定向。NDP 替代了 IPv4 的 ARP，但同样依赖链路本地通信。

## 过渡与边界

双栈（IPv4 + IPv6）是最常见过渡方式；隧道把一种协议封装在另一种里；NAT64/DNS64 让纯 IPv6 客户端访问 IPv4 服务，但只适用于特定场景。IPv6 设计上不依赖 NAT，不等于没有防火墙；安全策略仍要显式配置。

常见误解：`fec0::/10` 站点本地地址已被废弃，不要再用；IPv6 地址不是“更长所以更慢”，路由查找与首部处理另有一套优化。只配 IPv6 但 DNS 不返回 AAAA，应用仍可能走 IPv4。

## 参考资料

- RFC 8200, IPv6 Specification：https://www.rfc-editor.org/rfc/rfc8200
- RFC 4291, IPv6 Addressing Architecture：https://www.rfc-editor.org/rfc/rfc4291
- RFC 4861, Neighbor Discovery for IPv6：https://www.rfc-editor.org/rfc/rfc4861
