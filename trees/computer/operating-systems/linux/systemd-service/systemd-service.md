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

unit 文件放在 `/usr/lib/systemd/system/`（发行版提供）或 `/etc/systemd/system/`（管理员覆盖）。同名 unit 以 `/etc` 优先；不要直接改 `/usr/lib` 下的文件，升级会被覆盖。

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
- systemd.timer 手册：https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html
