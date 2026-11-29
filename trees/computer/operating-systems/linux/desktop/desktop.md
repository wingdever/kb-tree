---
description: "Display servers, desktop shells, toolkits and application registration standards."
描述: "显示服务器、桌面壳、工具包与应用注册标准。"
name: "Linux Desktop Environments"
名称: "Linux 桌面环境"
---

# Linux 桌面环境

## 定义

Linux 桌面环境是图形用户界面的整套组件：显示服务器或合成器、窗口管理、桌面壳、设置中心、文件管理器、应用启动器与主题。它不是内核的一部分；同一内核可以跑 GNOME、KDE、XFCE，也可以不跑图形界面。

## 组成

- **显示协议**：X11 是传统网络透明协议；Wayland 把合成器与客户端协议重新设计，输入、渲染与安全模型不同。
- **合成器/窗口管理**：Mutter（GNOME）、KWin（KDE）、Sway/wlroots 等负责窗口布局、装饰、输入焦点与特效。
- **工具包**：GTK 与 Qt 是两套常见 GUI 工具包；应用外观与行为受工具包与主题影响。
- **桌面壳**：面板、活动视图、Dock、通知、锁屏；GNOME Shell 用扩展扩展功能。
- **配置后端**：GSettings/dconf 存配置；`gsettings` 读写键值，`dconf` 是底层数据库。
- **应用注册**：`.desktop` 文件描述名称、图标、启动命令、MIME 类型；放在 `/usr/share/applications` 或 `~/.local/share/applications`。

## 显示管理器与会话

显示管理器（GDM、LightDM、SDDM）负责登录与启动会话；会话类型分 X11 与 Wayland。`systemctl status display-manager` 看当前显示管理器；`loginctl` 看会话与用户。远程图形转发（X11 forwarding）与本地 Wayland 的安全模型不同，不能假设所有应用都能远程显示。

## 边界

桌面环境不是“装个主题”那么简单：驱动、GPU、输入法、字体、缩放、屏幕共享、剪贴板与快捷键都依赖协议与工具包。Wayland 下全局快捷键、屏幕录制、远程控制受安全限制，需要 portal 授权；X11 应用通过 XWayland 兼容，但可能有缩放与输入问题。混装多个桌面环境可能带来会话文件、主题与默认应用冲突。

## 参考资料

- GNOME 文档：https://docs.gnome.org/
- freedesktop.org 规范：https://www.freedesktop.org/standards/
- Wayland 文档：https://wayland.freedesktop.org/docs/html/
