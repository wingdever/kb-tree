---
description: "The command interpreter that handles commands, variables, pipes, redirection and scripts."
描述: "解释命令、变量、管道、重定向与脚本执行环境。"
name: "Linux Shell"
名称: "Linux Shell"
---

# Linux Shell

## 定义

Shell 是用户与操作系统之间的命令解释器：它读取命令行，做变量展开、引号处理、管道与重定向，再调用外部程序或执行内建命令。Shell 不是内核的一部分；它是用户态程序，可以替换（bash、zsh、fish、dash 等）。

## 命令执行模型

一条命令通常经历：分词 → 展开（变量、通配、命令替换）→ 引号去除 → 重定向 → 执行。管道把前一个进程的标准输出接到后一个进程的标准输入；重定向把文件描述符接到文件或设备。

退出状态是脚本控制流的基础：`0` 表示成功，非零表示失败；`&&` 在前一条成功时执行后一条，`||` 在前一条失败时执行后一条。`set -e`、`set -u`、`set -o pipefail` 能提前暴露错误，但也会改变脚本行为，不能无脑加。

## 边界

Shell 适合编排命令、文件操作与短脚本，不适合复杂数据结构、精细错误处理与高性能计算。解析用户输入、拼接命令、处理文件名中的空格与换行时，引号与数组比字符串拼接更安全；把不可信输入直接交给 `eval` 或未加引号的变量，等于制造命令注入。

## 参考资料

- GNU Bash 官方手册：https://www.gnu.org/software/bash/manual/
- Linux man-pages, sh：https://man7.org/linux/man-pages/man1/sh.1.html
