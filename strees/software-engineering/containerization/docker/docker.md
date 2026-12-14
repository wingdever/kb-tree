---
description: "Docker: build, run and ship containerized apps; images, Compose, Engine, plus the host-container boundary and cross-boundary IPC"
描述: "Docker：构建、运行与交付容器化应用的平台，含 Dockerfile、镜像、Compose、Engine，以及容器内外的通道与跨边界通信"
name: "Docker"
名称: "Docker"
---

# Docker

Docker 官方把应用开发定位为「构建、保护并交付容器化应用」（Build, secure, and ship containerized applications）。Docker 是**围绕容器化应用的平台与工具体系**，而不是容器本身；容器是它用来打包与运行的单元。

## 容器：隔离运行的进程

Docker 官方定义容器为「计算机上的一个普通进程，例如 Node.js server，但以隔离方式运行」。它具备三点：

- **自己的文件系统**：只见启动时提供的文件——自己的操作系统文件、运行时、库；看不到宿主机文件，其他项目也看不到它。
- **自己的系统视图**：见自己的进程、网络接口与主机名，而非宿主机的其余部分。
- **可设资源上限**：可以 cap 内存与 CPU 用量。

容器解决的问题是「在一台机器能跑、在另一台机器失败」：把应用与运行所需的一切打包，使它在每台装有 Docker 的机器上行为一致。因为依赖都在内部，容器不依赖宿主机装了什么；一个项目的后端可以跑 Node.js 22，另一个项目跑旧版 Node.js，互不影响；删除容器不改变机器上其他内容。通常按应用组成部分分别运行容器——一个给后端、一个给数据库，各自独立启停与替换。

## 与虚拟机的区别

官方定义虚拟机是「伪装成一整台计算机」来隔离软件：每个 VM 启动完整操作系统，包括自己的内核。容器不启动操作系统，仍是进程，共享宿主机内核。

- **启动与体积**：没有 guest OS 要启动，所以容器约 1 秒内启动、体积更小，一台机器能跑很多个。
- **隔离强度**：VM 更强——容器靠共享的内核彼此分隔，VM 靠 hypervisor 创建的硬件边界分隔。
- **实践中共存**：云服务器通常是 VM，每个 VM 上跑很多容器；macOS/Windows 上 Docker Desktop 会在它管理的一个小型 Linux VM 里跑 Linux 容器，因为 Linux 容器需要共享 Linux 内核。

## 内外边界：六条通道

容器不是一只盒子，边界是一组**视图**（namespaces）加一组**限额**（cgroups）。容器里的进程就是宿主机上的普通进程，被换了视图、被限了资源；凡需要内外交换的东西，都必须走一条显式通道。判断隔离够不够，只需数这些通道各被打开多少。

| 通道 | 机制 | 默认状态 | 风险 |
|---|---|---|---|
| 内核 | 共享宿主机内核，容器内没有自己的内核，系统调用直通宿主 | 完全连通 | 内核漏洞即逃逸；容器不宜作为强多租户隔离 |
| 进程 | 容器进程在宿主 `ps` 可见；PID namespace 只让它"以为"自己是 PID 1；`docker exec` 是在同一组 namespace 里再起一个进程 | 单向可见：宿主看得见里面，里面看不见外面 | `--pid=host` 会拆掉这层视图 |
| 文件系统 | 镜像只读层与可写层落在宿主 `/var/lib/docker/overlay2`；bind mount 直接映射宿主路径；volume 落在 `/var/lib/docker/volumes` | 默认不连通，只有挂载点连通 | 挂宿主目录等于把宿主文件交给容器；容器改文件即改宿主文件 |
| 网络 | 独立 netns，veth 一对连到 `docker0` 网桥；出方向 MASQUERADE 做 NAT，`-p` 发布端口是 DNAT | 出通、入不通（单边默认） | 容器可主动访问宿主与内网，是横向移动的常见起点 |
| 资源 | cgroups 限 CPU、内存、PID 数；超内存由宿主 OOM killer 杀进程 | 只限不断 | 不设 limits 时一个容器能拖垮整机 |
| 日志与设备 | stdout/stderr 由日志驱动写到宿主；`/dev` 只暴露子集；capabilities、seccomp、AppArmor 收窄系统调用 | 日志单向出，设备默认不进 | 挂 `/var/run/docker.sock` 等于交出宿主 root；`--privileged` 基本拆掉边界 |

还有两处容易被漏掉：时间与主机名来自宿主内核，容器改不了，`/etc/hosts`、`/etc/resolv.conf` 由 Docker 注入；内核参数分两类，`net.*`、`ipc.*`、`uts.*` 是 namespaced 的，容器里改不影响宿主，而 `vm.max_map_count`、`kernel.core_pattern` 是宿主全局的，容器里改会改到整台机器。

## 进程隔离与跨边界通信

PID namespace 只负责"看见谁"和"能给谁发信号"，它不阻断进程间通信。通信能力由 **namespace 组合 + 挂载 + capabilities** 共同决定，单看"进程隔离"会得出错误结论。

**被隔离掉的**：

- System V 信号量/消息队列与 POSIX 消息队列走 IPC namespace，默认每个容器一套，互不可见；`--ipc=host` 或 `--ipc=container:<id>` 才会共享。
- 共享内存默认是独立的 `/dev/shm`（tmpfs，常见上限 64 MB），跨容器看不到同一块。
- 抽象 Unix socket（`@name` 形式）属于网络命名空间，只有 `--network=host` 才与宿主共享。
- 信号只能发给同 PID namespace 里的进程，容器内看不到宿主 PID，所以不能"按 PID 直接杀"。
- `ptrace` 默认没有 `CAP_SYS_PTRACE`，附加不到别的 namespace 里的进程。

**仍然连通的**：

- **文件是最大的桥**：普通 Unix socket 是一个文件，只要 socket 文件通过 bind mount 出现在容器里，跨边界通信就成立。`/var/run/docker.sock`、dbus、ssh-agent 都属于这一类——挂进去等于把对应服务的控制权交出去。
- **TCP/UDP** 是跨 netns 的正路：veth 加网桥加 NAT，容器能主动连宿主服务；Linux 上要访问宿主自身，需 `--add-host=host.docker.internal:host-gateway`，Docker Desktop 已内置该名字。
- **文件描述符传递**：`SCM_RIGHTS` 可以经 Unix socket 把 fd 交给另一个进程，`memfd` 这类无路径共享内存就靠它跨界，绕过文件系统检查。
- **信号并非绝对安全**：默认未启用 user namespace 重映射时，容器内 root 仍带 `CAP_KILL`，若知道宿主 PID，可以直接杀掉宿主进程。`--pid=host` 更进一步，把整张进程表交给容器看。

所以"进程隔离"挡的是**发现与命名**，不是通信本身；想真正切断，要同时收掉挂载点（不挂 socket、不挂宿主目录）、限制网络模式、砍掉 capabilities，而不是只靠 namespace。

## 文件系统：同一块磁盘，两套挂载视图

容器的根文件系统不是"虚拟磁盘"，它就是宿主磁盘上的一组目录，被 OverlayFS 合成后挂成 `/`。三层对象都在宿主同一个数据目录下（默认 `/var/lib/docker/overlay2/<id>/`）：

| 角色 | 位置 | 性质 |
|---|---|---|
| 镜像层 `lowerdir` | 各层目录，多层用 `:` 串起来 | 只读，多容器共享同一批目录 |
| 容器可写层 `upperdir` | 每个容器一份 | 可写，容器删掉就一起删 |
| 合并视图 `merged` | 由 OverlayFS 挂出 | 容器看到的 `/`，等同它的挂载点 |

所以在宿主上 `ls /var/lib/docker/overlay2` 看到的是普通目录和普通文件；没有第二套文件系统，只有同一批 inode 的另一种视图。

**限制手段不是"文件权限白名单"，而是挂载命名空间。** 容器进程有自己的一张挂载表，根由 `pivot_root` 换掉；宿主路径不在这张表里，对容器就"不存在"——不是拒绝访问，是连名字都没有。Docker 不提供"只允许访问这几个路径"的路径级策略；能访问什么，等于挂载表里有什么。想收紧只能靠三样东西：挂载只读（`ro`）、根文件系统只读（`--read-only`）、以及 AppArmor/SELinux 的策略。

**权限仍按 uid/gid 判定，这点常被误解。** 默认没有 user namespace 重映射时，容器里的 root 就是宿主的 uid 0，通过 bind mount 写出来的文件在宿主上属主也是 root；启用 `userns-remap` 或 rootless 后，容器内的 0 被映射成宿主的从属 uid（常见 100000 起），于是同样的写操作在宿主上归属变了——这正是 rootless 下 bind mount 报权限错误的根源，不是 Docker 的 bug。

**写入语义有三条硬事实：**

- **copy-up**：第一次写下层文件时，整个文件被复制到 `upperdir` 再改，写一个字节也可能复制整份文件，大文件与数据库类负载有明显写放大。
- **whiteout**：在下层删除文件，实际是在上层留一个标记，下层原文件不动，所以镜像永远不会被容器改坏。
- **POSIX 偏差**：同一文件先用只读打开、再以读写打开，copy-up 生效后两个 fd 可能指向不同 inode，依赖"同一文件同一 inode"的程序会出错。

**容器内还有一批不属于镜像的挂载**：`/proc`、`/sys`（默认只读）、`/dev`（tmpfs，只暴露设备子集）、`/dev/shm`（独立 tmpfs，常见上限 64 MB），以及 `/etc/hosts`、`/etc/resolv.conf`、`/etc/hostname` 三个由运行时注入的文件。改这些不等于改镜像。

**数据该放哪，取决于生命周期：**

- 可写层：随容器删除而消失，只适合临时文件；`docker diff` 能看改了什么，`docker cp` 能把文件捞出来。
- volume：宿主上由 Docker 管理的目录（`/var/lib/docker/volumes`），首次使用会把镜像里对应路径的内容复制进来，适合数据库与需要备份的数据。
- bind mount：宿主任意路径，Docker 不管理、不做属主修正；`-v` 会在宿主上按需创建空目录（属主 root），`--mount` 不创建而是报错。挂到已有配置目录会**遮住镜像里的内容**，这是"改了配置不生效"的常见原因。

把根挂成只读再加 `--tmpfs /tmp`，是让容器"只能写该写的地方"的实用做法：任何意外的原地修改会立刻报错，而不是悄悄写进可写层。

## OverlayFS：把多个目录叠成一个视图

OverlayFS 是 Linux 内核自带的**联合挂载文件系统**（union mount）。它不格式化磁盘、不管理块设备，也不产生自己的镜像文件；它做的事只有一件：把若干个已存在的目录叠成一个目录，对外呈现为一次挂载。

```
mount -t overlay overlay \
  -o lowerdir=/l3:/l2:/l1,upperdir=/up,workdir=/work /merged
```

四个角色：

| 角色 | 说明 | 谁在用 |
|---|---|---|
| `lowerdir` | 一个或多个只读层，**左边的优先**（靠前的层遮住靠后的） | 镜像的每一层 |
| `upperdir` | 唯一的可写层，所有修改落在这里 | 容器的可写层 |
| `workdir` | 内核内部暂存区，必须与 `upperdir` 同属一个文件系统 | Docker 自动建，users 不用管 |
| `merged` | 叠加后的统一视图，就是挂载点 | 容器的 `/` |

**四个基本动作**

- **查找**：在 lowerdir 各层自上而下找第一个匹配，找不到再看 upperdir；目录则合并——上层与下层的同名目录内容会拼在一起。
- **读**：直接读命中的那一层，不复制任何东西。
- **写**：目标在下层时先做 **copy-up**——把整个文件复制到 upperdir，再在副本上写；之后读到的都是副本。
- **删**：下层文件不能真删，于是在 upperdir 建一个 **whiteout**（字符设备 0/0，或 `trusted.overlay.whiteout` 扩展属性）把下层同名文件遮住；如果删的是整个下层目录，则给上层目录打 **opaque** 标记（`trusted.overlay.opaque=y`），让它完全遮住下层同名目录。

### copy up 逐帧

拿一个具体场景走一遍：镜像里有两层，`L1` 是基础层（含 `/etc/nginx/nginx.conf`），`L2` 是应用层，容器启动后 `upperdir` 是空的。现在容器里执行 `echo x >> /etc/nginx/nginx.conf`。

1. **解析路径**：先查上层有没有 `etc`，没有；再按 `L2 → L1` 顺序查下层，在 `L1` 找到。目录本身不复制，两层同名目录在视图里合并。
2. **定位文件**：`etc/nginx.conf` 在上层不存在，命中 `L1` 的只读文件。
3. **判定需要写**：`open()` 带写意图，而目标在下层。OverlayFS 触发 copy up。
4. **建副本**：在 `upperdir` 里按同样的路径建文件，复制 mode、uid/gid、时间戳与扩展属性；**数据整份复制**，不是只复制要改的块。
5. **原子落位**：副本先写成临时名，再 rename 到位——这一步依赖 `workdir`，因为 rename 需要同一文件系统内的原子操作。
6. **写副本**：真正的 `write()` 落在 upperdir 的副本上。此后任何新的 `open()` 都命中上层，看到的都是副本；下层原文件一个字节没动，共享同一层的其他容器看到的仍是原内容。

**为什么必须整份复制**：下层被多个容器共享且挂载为只读，不能原地修改，否则一个容器的改动会污染所有容器。OverlayFS 没有块级引用计数，做不到"只复制被改的那一段"，所以复制单位是文件。

**这条路径的代价，逐条对应**

- **写放大**：追加一行也要复制整份文件。2 GB 的数据文件追加一行，`upperdir` 立刻多出 2 GB，首次写入的延迟等于磁盘复制 2 GB 的时间。
- **磁盘翻倍**：下层那份仍在，上层又存一份，`docker system df` 的容器占用会突然跳一大截。
- **inode 变化**：copy up 后是新 inode。之前已经打开的只读 fd 仍指向下层旧 inode，之后的 fd 指向新 inode——同一路径两个 fd 看到的内容可以不一致，这就是前面说的 POSIX 偏差。
- **硬链接断裂**：副本是独立文件，原来指向同一 inode 的多个路径会各自复制，链接关系消失。
- **稀疏文件可能变实**：带空洞的文件复制时可能被填实，占用大于逻辑大小。
- **目录 rename 的坑**：重命名下层目录时，若未开启 `redirect_dir`，可能触发整个目录树的 copy up，比单文件更贵。

**什么会触发、什么不会**：只读打开、只读 `mmap` 不触发；`chmod`、`chown`、`truncate`、写 `mmap` 都会触发；开启 `metacopy=on` 时纯元数据修改只复制元数据、不搬数据，但读路径会多一跳。这也解释了为什么数据库、日志追加、大文件处理不该待在可写层——它们每一次写都在赌 copy up 的规模。

**它不是快照，也不是 CoW 块设备。** 层与层之间共享的是"只读目录"，不是块或 extent；copy-up 是文件级整份复制。这带来三个实际后果：写放大（改一字节复制整份文件）、inode 号在 copy-up 后变化、可写层随写入单调增长且不会自动回收。

**几个必须知道的限制**

- `upperdir` 与 `workdir` 必须在同一文件系统上，且底层文件系统要支持 `d_type`；XFS 需 `ftype=1`，否则 overlay2 直接不可用。
- 内核 3.18 起进入主线；早期版本对 overlay on overlay（在容器里再跑容器）支持不好。
- 语义不是完整 POSIX：同一文件经 copy-up 后，先打开的只读 fd 与后来的 fd 可能指向不同 inode；部分 xattr 与 `NFS export` 需要额外开关（`index=on`、`nfs_export=on`）。
- 数据库、大量随机写、频繁改大文件的负载不适合放在可写层，应换成 volume。
- rootless 场景下内核 overlay 需要较新的 user namespace 支持，不满足时用 `fuse-overlayfs` 在用户态实现同样的联合视图，性能略低。

**为什么 Docker 默认选它**：不需要预先格式化专用分区，任何支持 `d_type` 的 ext4/XFS 都能用；启动容器不复制任何数据，只建一个空 upperdir，所以秒级甚至更快；多个容器共享同一批只读层，省磁盘也省 page cache。代价就是 copy-up 与可写层增长——`docker system df` 看到的镜像/容器占用，本质上就是这些目录的磁盘用量。

## 平台组成

- **Docker Engine**：构建与运行容器的核心运行时。
- **Dockerfile**：定义镜像构建步骤的指令文件；每层指令生成一层，配合多阶段构建、缓存顺序等实践使用。
- **镜像**：分层只读模板，推送到 registry（如 Docker Hub）供分发。
- **Compose**：用 YAML 定义多容器应用的服务、网络与卷，一条命令启停整套环境。
- **Docker Desktop**：面向开发者的桌面应用，内置 Engine、CLI、Compose 与 UI，在 macOS/Windows 上以小型 Linux VM 承载 Linux 容器。

## 与 OCI 和编排的关系

Docker 的镜像和运行时遵守 OCI 规范，因此镜像能被其他符合 OCI 的工具消费；运行时链路是镜像经解包成为 bundle，再由底层运行时创建进程。生产规模的多节点部署通常由 Kubernetes 等编排平台接管，Docker 更多承担**构建镜像与本地/单机运行**的角色；Kubernetes 通过 CRI 调用容器运行时，而非直接调用 dockerd。

## 安装与权限边界

Docker Engine 的安装应以官方仓库或发行版包为准。不同发行版的包名、版本和仓库配置不同，旧教程里的固定版本号、第三方镜像地址不能直接照抄；生产环境应固定版本并记录来源。

**rootless 与 docker 组是两种不同边界：**

- 把用户加入 `docker` 组，等于让该用户获得管理 Docker 的权限。Docker 守护进程通常以 root 运行，能挂载宿主机目录、修改网络与内核参数，因此这个权限实际上接近 root，不适合多用户共享机器。
- rootless 模式让 Docker 守护进程和容器都以普通用户身份运行，借助 user namespace 隔离。它需要 `newuidmap`/`newgidmap` 和 `/etc/subuid`、`/etc/subgid` 中足够的从属 UID/GID；安装后可用 `dockerd-rootless-setuptool.sh install` 配置用户级服务，再用 `systemctl --user` 管理。
- 要让 rootless 服务在用户未登录时也启动，需要 `loginctl enable-linger <user>`。rootless 的隔离强度仍低于虚拟机，不能替代对不可信镜像的审查。

**registry mirror 与内核参数：**

- `registry-mirrors` 配在 `/etc/docker/daemon.json`，只应使用可信镜像源；改完需要重启 Docker 守护进程。第三方镜像站可能缓存过期或被篡改，不能当作官方 registry 的等价替代。
- `vm.max_map_count` 是部分工作负载的要求，例如 Elasticsearch 需要较高的映射计数；它不是所有容器的通用前提，不应无条件写进每台机器的初始化脚本。
- Docker Compose 优先使用官方插件形态 `docker compose`；单独下载二进制适合特殊环境，但要固定版本并校验来源。

## 常用清理

```bash
docker ps -a                 # 查看所有容器，包括已停止的
docker stop <container>      # 停止运行中的容器
docker rm <container>        # 删除容器
docker image prune           # 删除悬空镜像
docker image prune -a        # 删除未被容器使用的镜像
docker rmi <image>           # 删除指定镜像
```

容器和镜像是两层对象：`docker rm` 删除容器实例，`docker rmi` 删除镜像；先删容器再删镜像，否则镜像会被容器引用。`docker image prune -a` 会清掉所有未被使用的镜像，执行前要确认没有离线镜像或回滚版本依赖它。

## 常见失败模式

- 把容器当轻量 VM：在容器里跑多个进程、装 SSH、原地改配置。
- 依赖宿主机已安装内容，破坏"一次构建、到处运行"的前提。
- 用可变 tag 分发镜像，同一 tag 在不同时间拉到不同内容。
- 镜像烘焙密钥，或把明文凭据打进层。
- 数据写进容器可写层而非 volume，容器替换时数据丢失。
- 用 Compose 跑多容器本地环境，却把这套配置直接当生产编排方案。
- 把 `/var/run/docker.sock` 或 ssh-agent 的 socket 挂进容器，等于开了一条受信任的后门。
- 用 `--ipc=host` 图省事，把信号量与共享内存直接摊给宿主。
- 以为 PID namespace 能挡住杀进程，忽略容器内 root 仍持有 `CAP_KILL`。
- 在容器里改 `/etc` 或装包，期待重启后还在——可写层随容器一起消失。
- bind mount 一个空目录到 `/etc/nginx`，把镜像里的配置整个遮住。
- 数据库直接跑在可写层，copy-up 造成写放大，容器一删数据全丢。
- 用 `-v /host/path` 让 Docker 在宿主上凭空造出一个 root 拥有的空目录。
