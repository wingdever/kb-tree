---
description: "A front-end on Debian-based distributions that resolves dependencies and installs or upgrades packages from repositories."
描述: "Debian 系发行版中解析依赖并从软件源安装、升级包的前端。"
name: "APT Package Management"
名称: "APT 软件包管理"
---

# APT 软件包管理

## 定义

在 Linux 发行版中，APT 是 Debian 系的软件包管理前端，后端由 `dpkg` 执行实际的安装、卸载与文件落地。APT 读取软件源元数据，解析依赖，决定要下载与安装哪些包；它不负责编译源码，也不等于某个具体命令。

`apt` 是面向用户的命令行入口，`apt-get` 与 `apt-cache` 是更早的稳定脚本接口。交互式使用 `apt` 更方便，脚本里常保留 `apt-get` 以获得更稳定的输出与行为。

## 软件源与索引

软件源配置在 `/etc/apt/sources.list` 与 `/etc/apt/sources.list.d/` 下；较新的 Debian 系格式使用 `.sources`（deb822）。每个源包含发行版代号、组件与架构。

`apt update` 只刷新包索引，不升级已安装的包；`apt upgrade` 才根据索引安装可用升级。`apt full-upgrade` 允许为解决依赖而移除或新增包，风险高于普通升级。生产环境要先看计划、做快照/备份，不要在生产机上直接全量升级。

现代 APT 已弃用 `apt-key`。第三方源应把公钥放到 `/etc/apt/keyrings/`，并在源条目里用 `signed-by=` 指定，避免把密钥加到全局信任。不要用 `curl | sudo bash` 之类不可审计的方式装源。

## 常用操作

```bash
sudo apt update
apt search <keyword>
apt show <package>
sudo apt install <package>
sudo apt remove <package>
sudo apt purge <package>
sudo apt autoremove
```

`remove` 保留配置文件，`purge` 连配置一起删；`autoremove` 会删除被判定为不再需要的自动依赖，执行前要确认列表。安装本地 deb 可用 `sudo apt install ./package.deb`，让 APT 解析依赖。

## 常见错误

- 把 `apt update` 当成“升级系统”，只刷新索引就以为已打补丁。
- 混用不同发行版/版本的软件源，造成依赖地狱。
- 只做 `apt upgrade` 的一部分包，形成部分升级；需要完整升级时用 `full-upgrade` 并先读计划。
- 用 `apt-key` 或全局信任第三方密钥；应使用 keyring + `signed-by`。
- 不锁定版本、不读变更日志，直接在生产上自动升级内核与关键服务。

## 参考资料

- Debian apt manpage：https://manpages.debian.org/bookworm/apt/apt.8.en.html
- Debian apt-get manpage：https://manpages.debian.org/bookworm/apt-get/apt-get.8.en.html
- Ubuntu APT 指南：https://help.ubuntu.com/community/AptGet/Howto
