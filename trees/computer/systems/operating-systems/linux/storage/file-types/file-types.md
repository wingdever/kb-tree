---
description: "Regular files, directories, links, devices, pipes, sockets and ELF."
描述: "普通文件、目录、链接、设备、管道、套接字与 ELF。"
name: "Linux File Types"
名称: "Linux 文件类型"
---

# Linux 文件类型

## 定义

Linux “一切皆文件”是抽象：普通文件、目录、符号链接、设备、FIFO、套接字都通过文件描述符访问，但内核对象不同。`ls -l` 第一个字符标识类型，`file` 根据内容猜格式；扩展名不是类型，`README` 与 `README.txt` 都可能是文本。

## 类型

- `-` **普通文件**：文本、二进制、可执行；内容与权限分离。
- `d` **目录**：名字到 inode 的映射；目录本身也是文件，但有 `./`、`..` 与链接数。
- `l` **符号链接**：保存目标路径，跨文件系统；硬链接是同一 inode 的多个目录项，不能跨文件系统，不能链接目录。
- `c` **字符设备**：按字节流访问，如 `/dev/tty`、`/dev/random`。
- `b` **块设备**：按块访问，如 `/dev/sda`、`/dev/nvme0n1`。
- `p` **FIFO/命名管道**：无亲缘进程间单向字节流，读写阻塞。
- `s` **套接字**：进程间通信端点，文件系统里的 socket 只是名字。

## inode 与 ELF

inode 存元数据（权限、所有者、大小、时间、数据块位置），文件名在目录项里；删除文件是删目录项，打开的文件仍占 inode 直到关闭。硬链接共享 inode，符号链接有自己的 inode。ELF 是可执行与可链接格式：`readelf -h/-l/-S/-s` 看头、程序头、节、符号；`objdump -d` 反汇编。PIE 让可执行文件加载地址随机化，增强 ASLR。

## 设备与特殊文件

`/dev/null` 丢弃写、读返回 EOF；`/dev/zero` 读零；`/dev/random` 与 `/dev/urandom` 提供随机数；`/dev/kmsg` 内核日志；`/dev/mem` 物理内存（通常受限）。设备文件的主/次设备号由内核驱动绑定；`mknod` 需要权限。容器里设备节点要显式映射，不能假设宿主 `/dev` 全可见。

## 边界

文件类型不是安全边界：可执行权限、`setuid`、符号链接与挂载点都能被滥用。`file` 只看魔数，可能误判；扩展名可任意改。硬链接不能跨文件系统；符号链接可以指向不存在目标（悬空链接）。FIFO 与 socket 的阻塞/权限问题会让脚本挂起，超时要自己设。

## 参考资料

- Linux man-pages, file：https://man7.org/linux/man-pages/man1/file.1.html
- Linux man-pages, inode：https://man7.org/linux/man-pages/man7/inode.7.html
- Linux man-pages, ELF：https://man7.org/linux/man-pages/man5/elf.5.html
- Linux 内核文件系统：https://www.kernel.org/doc/html/latest/filesystems/
