---
description: "User-mode SLiRP, tap/bridge, port forwarding and NIC models."
描述: "用户态 SLiRP、tap/bridge、端口转发与网卡模型。"
name: "QEMU Networking"
名称: "QEMU 网络"
---

# QEMU 网络

## 定义

QEMU 网络分两层：Guest 看到的网卡（e1000、virtio-net、rtl8139）与宿主侧的 backend（user/SLiRP、tap、bridge、socket、vhost-user）。选错 backend，Guest 能拿到 IP 但别人访问不到，或者根本不通。

## 常见模式

- **user（SLiRP）**：默认模式，QEMU 内置用户态 NAT。Guest 可访问外网，宿主不能直接访问 Guest；不支持 ICMP，所以 `ping` 不通但 TCP/UDP 可用。端口转发 `hostfwd=tcp::8080-:80` 把宿主 8080 转到 Guest 80。无需 root。
- **tap**：创建虚拟网卡，把 Guest 接到宿主网桥或路由；Guest 像局域网主机，能被宿主与其他机器访问。需要 root/`CAP_NET_ADMIN`，要配置 IP、路由与防火墙。
- **bridge**：把 tap 加入宿主网桥，Guest 与物理网络同网段；适合需要真实 LAN 地址的场景。
- **socket/vhost-user**：把网络后端拆到另一个进程或主机，常用于多虚拟机与用户态交换机。

## 网卡模型

`virtio-net` 是半虚拟化网卡，性能好、需要 Guest 驱动；`e1000` 模拟 Intel 千兆网卡，兼容性好但开销大；`rtl8139` 更老。Guest 没有对应驱动时，换模型也无效。

## 排查

Guest 内 `ip addr`、`ip route`、`ping` 网关；宿主 `ip tuntap`、`brctl show`/`bridge link`、`iptables -t nat -L`；`tcpdump -i tap0` 看包是否进出。user 模式先确认 `hostfwd` 语法与 Guest 服务监听地址（`0.0.0.0` 还是 `127.0.0.1`）。bridge 模式检查网桥是否接对物理网卡、STP 与防火墙。

## 边界

user 模式不是完整 NAT，Guest 对外不可见；端口转发只覆盖指定端口。tap/bridge 需要宿主网络权限，配错会把宿主网络断掉。MAC 地址冲突、DHCP 冲突、VLAN 与 MTU 问题不会因为“QEMU 能启动”而消失。

## 参考资料

- QEMU 网络文档：https://www.qemu.org/docs/master/system/net.html
- QEMU 用户模式网络：https://www.qemu.org/docs/master/system/invocation.html
- Linux man-pages, ip-tuntap：https://man7.org/linux/man-pages/man8/ip-tuntap.8.html
