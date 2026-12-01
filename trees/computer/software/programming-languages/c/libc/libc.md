---
description: "Standard headers, syscall wrappers, ABI and dynamic linking."
描述: "标准头文件、系统调用封装、ABI 与动态链接。"
name: "C Standard Library and libc"
名称: "C 标准库与 libc"
---

# C 标准库与 libc

## 定义

C 标准库是 C 语言标准规定的函数与类型集合：字符串、内存、输入输出、数学、时间、 locale、信号等。libc 是实现这套接口的库，Linux 上常见 glibc、musl、bionic；它同时封装一部分系统调用，但不是内核本身。

## 组成

- **标准头**：`stdio.h`、`stdlib.h`、`string.h`、`math.h`、`time.h`、`ctype.h`、`errno.h` 等。
- **系统调用封装**：`open/read/write/close`、`fork/exec/wait`、`mmap`、`socket` 等由 libc 提供用户态入口，内核通过 syscall 指令或中断完成实际操作。
- **运行时启动**：`_start`、`__libc_start_main`、全局构造/析构、线程局部存储、环境变量与 `atexit`。
- **动态链接**：`ld.so` 在程序启动时解析共享库符号，按 SONAME 查找 `.so`，重定位后跳转。

## 静态库与动态库

静态库在链接时把目标代码复制进可执行文件，部署简单但体积大、升级要重链。动态库在运行时加载，多个进程共享代码页，升级库可能影响所有依赖者；ABI 不兼容会直接崩溃。Linux 共享库命名 `libname.so.x.y.z`，`x` 是主版本，主版本变化通常意味着 ABI 不兼容。

查找顺序大致是 `LD_LIBRARY_PATH` → `/etc/ld.so.cache` → 默认库目录；`ldconfig` 生成缓存与 SONAME 软链。`ldd`、`readelf -d`、`nm`、`objdump` 可检查依赖与符号；不要把 `ldd` 用在不可信二进制上，某些实现会执行目标程序。

## 边界

C 标准库只规定接口行为，不规定实现；同一函数在 glibc 与 musl 上性能、错误码、线程安全可能不同。`strtok`、`getenv`、`localtime` 等有静态状态，多线程要换 `_r` 版本或自己同步。`malloc` 失败要检查；`free` 后继续用是未定义行为。libc 不是安全边界：缓冲区溢出、格式化字符串、竞态仍要程序员防。

## 参考资料

- GNU C Library 手册：https://www.gnu.org/software/libc/manual/
- Linux man-pages：https://man7.org/linux/man-pages/
- musl libc：https://musl.libc.org/
