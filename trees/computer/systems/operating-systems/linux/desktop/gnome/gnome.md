---
description: "A Linux desktop environment built on GTK and Mutter."
描述: "基于 GTK 与 Mutter 的 Linux 桌面环境。"
name: "GNOME Desktop"
名称: "GNOME"
---

# GNOME

## 定义

GNOME 是一套基于 GTK 的桌面环境：GNOME Shell 提供活动视图、面板、通知与窗口概览，Mutter 是合成器与窗口管理器，GDM 是默认显示管理器，Settings 是设置中心。它遵循 freedesktop.org 的应用注册、MIME 与 D-Bus 标准。

## 组成与配置

- **GNOME Shell**：顶部面板、活动视图、Dock、扩展；扩展用 JavaScript 写，能改 UI 与行为，但升级 Shell 可能不兼容。
- **Mutter**：窗口布局、输入焦点、Wayland 合成、XWayland 兼容；GPU 驱动与渲染后端影响流畅度。
- **GDM**：登录与会话启动；`systemctl status gdm` 查看。
- **GSettings/dconf**：配置键值；`gsettings get/set org.gnome.shell favorite-apps` 改 Dock 收藏，`dconf dump /` 导出配置。
- **应用注册**：`.desktop` 文件放 `/usr/share/applications` 或 `~/.local/share/applications`；`xdg-open` 按默认应用打开，`xdg-mime` 查/设 MIME 关联。

## 扩展与主题

扩展通过 `gnome-extensions` 或 Extension Manager 安装；用户扩展在 `~/.local/share/gnome-shell/extensions`。Wayland 会话下重启 Shell 要用 `Alt+F2` 输入 `r`（X11）或注销重登；扩展报错看 `journalctl --user -u org.gnome.Shell`。主题、图标、字体缓存（`fc-cache`）不一致会造成界面异常。

## 边界

GNOME 不是“GTK 本身”：GTK 是工具包，GNOME 是桌面产品；KDE 用 Qt，不能把两者混为一谈。扩展能提升效率，也能拖慢 Shell、泄漏内存、破坏升级；装扩展要看维护状态与权限。Wayland 下屏幕共享、全局快捷键、远程桌面受 portal 限制，不是所有 X11 工具都能直接用。

## 参考资料

- GNOME 官方文档：https://docs.gnome.org/
- GNOME Shell 扩展：https://gjs.guide/extensions/
- freedesktop.org 应用规范：https://www.freedesktop.org/standards/
