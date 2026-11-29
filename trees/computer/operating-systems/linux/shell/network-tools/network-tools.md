---
description: "Layered troubleshooting with ip, ss, dig, curl and tcpdump."
描述: "ip、ss、dig、curl、tcpdump 的分层排查。"
name: "Linux Network Troubleshooting Commands"
名称: "Linux 网络排查命令"
---

# Linux 网络排查命令

## 定义

Linux Shell 网络排查按层进行：先看接口与地址，再看路由，再看端口与连接，再看 DNS，再看应用层请求，最后抓包。每一层都有对应的命令；不要一上来就抓包，也不要用 `ping` 通就判断服务正常。

## 分层工具

- **接口与地址**：`ip addr`、`ip link`、`ip -6 addr`；`ethtool eth0` 看链路速率、双工、驱动统计。
- **路由**：`ip route`、`ip -6 route`；`ip route get 1.1.1.1` 查实际选路。容器/网络命名空间用 `ip netns exec`。
- **端口与连接**：`ss -lntup` 看监听，`ss -tnp` 看已建立连接与进程；`netstat` 是旧工具，现代系统优先 `ss`。
- **DNS**：`dig +short example.com`、`dig @8.8.8.8 example.com`、`resolvectl query`；`/etc/resolv.conf` 与 systemd-resolved 可能同时存在。
- **HTTP**：`curl -v` 看请求/响应头，`curl -I` 只看头，`curl --resolve` 绕过 DNS 直连指定 IP，`-w` 输出状态码与耗时。
- **抓包**：`tcpdump -i eth0 -nn port 443`，`-w` 写 pcap 后用 Wireshark 分析；抓包需要权限，生产环境注意隐私与磁盘。
- **连通性**：`ping` 测 ICMP，`traceroute`/`tracepath` 测路径，`mtr` 连续统计；ICMP 被禁时 ping 不通不代表 TCP 不通。

## 排查顺序

1. 接口是否 up、有没有 IP、MTU 是否异常；
2. 路由是否存在、默认网关是否可达；
3. 目标端口是否监听、防火墙是否放行；
4. DNS 是否解析到预期地址；
5. TLS/HTTP 是否握手成功、证书是否过期；
6. 抓包看 SYN/ACK、重传、RST、丢包与延迟。

## 边界

`curl` 成功只证明这一条路径与这一次请求成功，不证明服务全局健康；`ss` 看到 LISTEN 不代表应用能处理请求。容器网络要看命名空间、veth、网桥与 NAT 规则，宿主机上的 `ss` 可能看不到容器内进程。抓包会看到明文与敏感信息，不能长期无授权保存。

## 参考资料

- Linux man-pages, ip：https://man7.org/linux/man-pages/man8/ip.8.html
- Linux man-pages, ss：https://man7.org/linux/man-pages/man8/ss.8.html
- curl 官方文档：https://curl.se/docs/
- tcpdump 官方文档：https://www.tcpdump.org/manpages/tcpdump.1.html
