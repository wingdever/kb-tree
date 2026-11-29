---
description: "Explains shell variables, environment variables, export, inheritance and startup files."
描述: "解释 Shell 变量、环境变量、导出、继承与启动文件。"
name: "Shell Environment Variables"
名称: "Shell 环境变量"
---

# Shell 环境变量

## 定义

Shell 变量是当前 Shell 进程内的名字值对；环境变量是导出给子进程的变量。区别不在命名，而在是否 `export`：没有导出的变量只影响当前 Shell，导出的变量会进入子进程的环境块。

## 变量类型

- **普通 Shell 变量**：`name=value`，当前 Shell 可见，不自动传给子进程。
- **环境变量**：`export name=value`，当前 Shell与子进程都可见；子进程修改不会回传父进程。
- **特殊变量**：`$0` 脚本名、`$#` 参数个数、`$@`/`$*` 参数列表、`$?` 上一条命令退出状态、`$$` 当前进程 PID、`$!` 最后一个后台进程 PID。

`PATH` 是冒号分隔的目录列表，Shell 按顺序查找外部命令；`HOME`、`USER`、`SHELL`、`LANG`、`PWD` 是常见环境变量。改变 `PATH` 时把新目录放前还是放后，决定它是否覆盖系统命令。

## 引用与展开

赋值时等号两边不能有空格。双引号内的 `$name` 会展开，单引号内不展开；`"$@"` 保留每个参数的分界，`$*` 会把参数拼成一个词。需要处理空格、通配符与空值时，引用变量几乎是必须的。

## 启动文件

登录 Shell 通常读 `/etc/profile` 与用户目录的 `~/.bash_profile`、`~/.bash_login`、`~/.profile` 中最先找到的一个；交互式非登录 Shell 通常读 `~/.bashrc`。不同 Shell、不同登录方式读的文件不同，把配置只写进一个文件，可能出现“终端里有、脚本里没有”。

## 安全边界

环境变量会传给子进程，也可能出现在进程列表、崩溃转储与日志里；不要把长期密钥、数据库密码直接 `export` 到公共环境。需要保密时用权限受限的配置文件、secret manager 或按进程注入，并限制 `/proc/<pid>/environ` 的访问。

## 参考资料

- GNU Bash 手册, 环境：https://www.gnu.org/software/bash/manual/html_node/Environment.html
- GNU Bash 手册, Shell 变量：https://www.gnu.org/software/bash/manual/html_node/Shell-Variables.html
