---
description: "Block devices, partitions, filesystems, mounting and capacity troubleshooting."
描述: "块设备、分区、文件系统、挂载与容量排查。"
name: "Linux Storage and Filesystems"
名称: "Linux 存储与文件系统"
---

# Linux 存储与文件系统

## 定义

Linux 把存储设备抽象成块设备：内核向上提供固定大小块的读写，文件系统再把块组织成文件、目录与元数据。分区只是把一块设备切成若干连续区间；分区不等于文件系统，挂载也不等于格式化。

## 设备、分区与文件系统

- `/dev/sdX`：SCSI/SATA/USB 类块设备；`/dev/nvme0n1`：NVMe 设备；分区追加 `pN` 或 `N`。
- 分区表：MBR 使用 512 字节扇区里的分区表，最多四个主分区，需要扩展分区容纳逻辑分区；GPT 使用 GUID 分区表，支持更多分区与更大磁盘，通常与 UEFI 配合。
- 文件系统：ext4、XFS、Btrfs、F2FS、FAT32/exFAT、squashfs 等；各自在元数据、日志、快照、压缩与只读能力上不同。

格式化（`mkfs`）是在分区上建立文件系统的数据结构；挂载（`mount`）是把文件系统接到目录树的一个挂载点。`/etc/fstab` 记录开机自动挂载，推荐用 UUID 而不是 `/dev/sdX`，因为设备名可能变化。

## 常用排查

```bash
lsblk -f
blkid
df -h
du -sh /path
findmnt
mount | column -t
```

`df` 看文件系统层已用空间，`du` 统计目录内容；两者不一致时要考虑已删除但仍被进程打开的文件、保留块、快照与稀疏文件。`fsck` 只能在未挂载或只读挂载时安全运行，不能对正在读写的根分区直接跑。

## 常见错误

- 把 `/dev/sdX` 当成稳定标识写进 `fstab`，换盘顺序后挂错。
- `mkfs` 选错分区，直接覆盖数据；执行前必须 `lsblk`、`blkid` 二次确认。
- 对已挂载读写文件系统跑 `fsck`，造成进一步损坏。
- 只看 `df` 不看 inode；小文件耗尽 inode 时仍有空闲字节。
- 把 RAID/LVM/文件系统快照当成备份；它们防不了误删与勒索加密。

## 参考资料

- Linux man-pages, mount：https://man7.org/linux/man-pages/man8/mount.8.html
- Linux man-pages, lsblk：https://man7.org/linux/man-pages/man8/lsblk.8.html
- Linux 内核文件系统文档：https://www.kernel.org/doc/html/latest/filesystems/
