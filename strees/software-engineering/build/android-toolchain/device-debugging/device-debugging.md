---
description: "Running and debugging Android apps on physical devices or emulators through adb, with an end-to-end verification path."
描述: "通过 adb 在真机或模拟器上运行调试 Android 应用，并给出端到端验收路径。"
name: "Android Device Debugging"
名称: "Android 设备调试"
---

# Android 设备调试

## 定义

在软件工程中，编译通过只证明产物可生成，不证明应用能在设备上运行。设备调试是工具链在设备侧的延伸：把 APK 装到运行目标上，观察行为并定位问题。

真机与模拟器不是两套调试方法，而是**同一条 adb 通道上的两类运行目标**：adb 守护进程同时管理 USB 连接的真机和本机启动的模拟器，安装、日志、shell 命令完全一致。差别只在目标从哪来，以及模拟器需要额外准备系统镜像与虚拟设备。

## adb 公共通道

- `adb devices` 列出目标及状态：`device` 为可用，`offline` 为连接异常，`unauthorized` 为未授权调试，`no device` 为未连接或守护进程未启动。
- `adb install -r <apk>` 安装或覆盖调试包；`-r` 表示保留数据重装，用于迭代调试。
- `adb uninstall <package>` 卸载应用及其数据。
- `adb logcat --pid=$(adb shell pidof -s <package>)` 只看目标进程的日志；应用没有日志打点时，按 pid 过滤比全局 logcat 更容易定位。
- `adb shell` 进入设备 shell，可查看应用私有目录、进程与端口占用。
- adb 守护进程默认监听 5037 端口，多个客户端共用；端口被占或守护进程版本不一致会表现为连接异常。

> 判断：真机与模拟器的安装、抓日志、卸载命令完全相同，调试脚本不必为两类目标分叉，只在「准备运行目标」这一段区分。

## 真机调试

1. 在系统设置中打开开发者选项，启用 USB 调试；需要安装 APK 时还要允许「通过 USB 安装应用」。
2. 用支持数据传输的 USB 线连接，在设备上确认调试授权弹窗。
3. `adb devices` 应显示序列号与 `device`；显示 `unauthorized` 时在开发者选项里撤销 USB 调试授权后重连。
4. 运行 `adb install -r` 后从桌面启动应用，观察权限弹窗与前台服务通知。
5. 调试 APK 用调试密钥签名，安装完成后可直接覆盖；不同签名密钥的旧包会触发 `INSTALL_FAILED_UPDATE_INCOMPATIBLE`，需先卸载。

## 模拟器调试

模拟器是本机上的虚拟设备，同样通过 adb 连接，但需要三件额外准备：

1. 安装组件：`sdkmanager "emulator" "system-images;android-35;google_apis;x86_64"`。系统镜像体积大，应放在空间充足的位置。
2. 创建虚拟设备：`avdmanager create avd -n <name> -k "system-images;android-35;google_apis;x86_64"`。
3. 启动：`emulator -avd <name>`。Linux 上依赖硬件虚拟化（KVM），`/dev/kvm` 不存在或无权限时模拟器会极慢或启动失败；需要启用 BIOS 虚拟化并把用户加入相应组。

启动后 `adb devices` 会自动出现模拟器实例，后续安装、日志、卸载命令与真机一致。模拟器适合重复验证与截图，真机更适合验证性能、通知与厂商权限弹窗。

## 端到端验收

构建产物装到设备后，按「先连通、再配置、后业务、最后离线」的顺序验证：

1. **连通**：启动应用，确认本地服务就绪、界面能加载；状态一直停在连接中说明后台服务没起来。
2. **配置**：首次启动通常会生成默认配置模板，其中密钥为空；进入设置补全凭据并保存，空凭据是「连不上模型」的常见原因。
3. **业务**：发起一次联网请求，观察流式输出与工具调用确认弹窗；拒绝授权应得到明确的拒绝结果，而不是卡住。
4. **离线**：断网后浏览本地持久化的数据，确认不依赖远端服务。
5. **文件**：通过系统文件选择器导入文件，再用应用内的读取功能回读，验证路径与编码。

> 判断：验收要分开联网与离线两条路径。只测联网会掩盖本地存储问题，只测离线会掩盖配置与鉴权问题。

## WebView 本地服务黑屏排查

WebView 加载应用内 loopback 服务时，黑屏只说明页面没有渲染，原因可能在进程、服务、网络或前端任一层。按下列顺序逐层排除，每层都能用一个命令给出确定结论：

1. **进程**：`adb shell pidof -s <package>` 无输出说明进程已退出，先查 `adb logcat -d -b crash` 的堆栈。
2. **前台 Activity**：`adb shell dumpsys activity activities | grep topResumedActivity`；若停在桌面，说明启动意图只拉起了进程与服务，用 `am start -n <package>/.MainActivity` 显式启动界面。
3. **端口监听**：`adb shell ss -ltn | grep <port>` 看本地服务是否在监听；绑定 IPv4 映射地址时会显示在 tcp6 的 `[::ffff:127.0.0.1]` 上，只查 tcp 表会漏判。
4. **静态资源**：`adb forward tcp:<port> tcp:<port>` 后在主机 `curl -i http://127.0.0.1:<port>/`，确认 HTML 与脚本返回 200；验证完移除 forward。
5. **DOM**：`adb shell uiautomator dump` 看 WebView 节点是否为空，区分「未加载」与「渲染异常」。
6. **前端运行**：按 pid 过滤 logcat 查 `Uncaught` / `TypeError`；没有日志打点时按全局 logcat 回看启动阶段。

两类常见根因：

- **端口重复绑定**：服务的 `onStartCommand` 每次都新建本地服务并 bind 同一端口，第二次抛 `BindException: EADDRINUSE` 且未捕获导致进程退出。用启动守卫避免重复初始化。
- **就绪信号不可达**：本地服务的 `start()` 内含无限 accept 循环且不返回，写在它之后的就绪广播永远不会执行，界面等不到加载信号。把接受循环放进独立协程，绑定完成后立即发信号；或让界面主动加载并在失败时重试，不依赖广播时序。

> 判断：逐层排除的价值在于每层都能否掉一类原因，避免凭「黑屏」直接猜前端代码。端口与 HTTP 都正常时，问题才落在 WebView 的加载时机上。

## 常见失败模式

- **`offline` / `unauthorized`**：USB 授权未确认或调试授权过期；撤销授权、重插数据线、重启 adb server。
- **`INSTALL_FAILED_*`**：`INSUFFICIENT_STORAGE` 为设备空间不足；`VERSION_DOWNGRADE` 为版本号低于已装版本；`UPDATE_INCOMPATIBLE` 为签名不一致。
- **模拟器起不来**：缺少 KVM、system image 未安装、AVD 名称写错；先查 `/dev/kvm` 与已装镜像列表。
- **端口冲突**：应用内 loopback 服务端口被占用时界面一直连接中；用 `adb shell` 查端口占用，或换端口后重装。
- **日志抓不到**：进程崩溃后 pid 失效，按包名过滤会漏掉启动阶段；改用全局 logcat 回看启动日志。
- **调试包当发布包**：调试密钥签名不可发布，发布需要自有密钥与签名配置。

## 一句话主线

**adb 是统一通道，真机与模拟器只是两类运行目标；先让 `adb devices` 出现 `device`，再安装、配置、按联网与离线两条路径验收，最后用按 pid 过滤的 logcat 定位问题。**
