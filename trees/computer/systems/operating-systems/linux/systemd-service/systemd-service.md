---
description: "Describing services, dependencies, ordering and timers with systemd units."
描述: "用 unit 描述服务、依赖、启动顺序与定时触发。"
name: "systemd Service Management"
名称: "systemd 服务管理"
---

# systemd 服务管理

## 定义

systemd 是 Linux 上常见的初始化系统与服务管理器，通常作为 PID 1 启动用户态。它把服务、设备、挂载点、套接字、定时器等统一抽象为 unit（单元），用依赖与顺序关系组织启动。

## 单元与依赖

常见 unit 类型：

- `.service`：后台服务或一次性任务；
- `.target`：一组单元的聚合，用来表达启动阶段；
- `.timer`：按时间触发另一个 unit；
- `.socket`：按套接字激活服务；
- `.mount` / `.path`：挂载点与文件路径触发。

依赖与顺序是两件事：`Wants=` 表示弱依赖，`Requires=` 表示强依赖；`After=`/`Before=` 只决定启动顺序，不表达依赖。常见写法是 `Requires=` 加 `After=`，既要求对方存在，又保证顺序。

unit 文件放在 `/usr/lib/systemd/system/`（发行版提供）或 `/etc/systemd/system/`（管理员覆盖）。同名 unit 以 `/etc` 优先；不要直接改 `/usr/lib` 下的文件，升级会被覆盖。用户级服务放在 `~/.config/systemd/user/`，用 `systemctl --user` 管理；要让用户服务在未登录时也随开机启动，需要为该用户开启 lingering。

## 服务单元示例

一个最小的系统级 Python 服务单元，放在 `/etc/systemd/system/demo.service`：

```ini
[Unit]
Description=Demo Python Service
After=network-online.target
Wants=network-online.target

[Service]
Type=notify
ExecStart=/usr/bin/python3 /opt/demo/demo.py
WorkingDirectory=/opt/demo
Environment=PYTHONUNBUFFERED=1
Restart=on-failure
RestartSec=5
User=demo

[Install]
WantedBy=multi-user.target
```

几个字段的边界：

- `Type=notify` 要求程序在初始化完成后主动通知 systemd；程序不支持通知时应改用 `Type=simple`，否则 systemd 会一直等到超时。
- `Environment=` 只适合放非敏感的环境变量；密钥、令牌不要写进 unit 文件或命令行，进程列表和日志都可能泄露。
- `User=` 指定的账号必须已存在；服务以专用低权限用户运行，比直接用 root 更安全。
- `WantedBy=` 只决定 `enable` 时挂到哪个 target，不会让服务立刻启动；启动仍要执行 `start` 或 `enable --now`。

## Python 服务就绪通知

`Type=notify` 的 Python 程序需要调用 `sd_notify`。常用做法是安装 `python3-systemd`，在资源初始化完成后发送 `READY=1`：

```python
import time
import systemd.daemon


def main():
    # 在这里完成端口监听、文件打开等初始化
    systemd.daemon.notify("READY=1")

    while True:
        print("working", flush=True)
        time.sleep(5)


if __name__ == "__main__":
    main()
```

如果程序要接收停止信号，应注册 `SIGTERM` 处理并在退出前清理资源；systemd 默认会给服务发送 `SIGTERM`，超时后再用 `SIGKILL`。没有 `sd_notify` 支持的程序不要强行使用 `Type=notify`。

## systemctl 操作

```bash
sudo systemctl start <unit>       # 现在启动
sudo systemctl stop <unit>        # 现在停止
sudo systemctl enable <unit>      # 开机自启
sudo systemctl enable --now <unit>
sudo systemctl status <unit>
sudo systemctl daemon-reload      # 改 unit 文件后重载配置
journalctl -u <unit> -f           # 看该服务日志
```

`start` 与 `enable` 不是一回事：前者只影响当前运行状态，后者只建立开机启动的依赖关系。改了 unit 文件但不 `daemon-reload`，运行中的服务仍可能用旧配置。

## 定时器

timer 通过 `OnCalendar=`、`OnBootSec=`、`OnUnitActiveSec=` 等触发。`Persistent=true` 让错过的触发在下次开机后补跑；`systemctl list-timers` 可看下一次触发时间。timer 只负责触发，实际工作仍由对应的 service 执行。

## 常见错误

- 只 `start` 不 `enable`，重启后服务消失；或只 `enable` 不 `start`，当前没运行。
- 改 unit 后不 `daemon-reload`，或忘了 `try-restart`/`restart`。
- 把 `After=` 当成依赖，对方没启动也继续跑。
- 服务脚本在前台阻塞、没写对 `Type=`，systemd 误判启动完成或超时。
- 直接改 `/usr/lib/systemd/system/`，升级后被覆盖。
- 把密钥、令牌写进 unit 的 `Environment=` 或命令行，暴露在进程列表与日志里。

## 参考资料

- systemctl 手册：https://www.freedesktop.org/software/systemd/man/latest/systemctl.html
- systemd.unit 手册：https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html
- systemd.service 手册：https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html
- systemd.timer 手册：https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html
- python-systemd 项目：https://github.com/systemd/python-systemd
