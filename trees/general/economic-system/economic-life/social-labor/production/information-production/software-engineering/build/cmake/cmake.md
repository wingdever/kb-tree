---
description: "A cross-platform build-system generator that models targets and generates native build files."
描述: "跨平台构建系统生成器，用目标模型生成原生构建文件。"
name: "CMake"
名称: "CMake"
---

# CMake

## 定义

CMake 是构建系统生成器，不是编译器，也不是直接的构建执行器。它读取 `CMakeLists.txt`，检测编译器、库与平台，生成 Makefile、Ninja、Visual Studio 或 Xcode 工程；真正的编译与链接由生成出来的原生工具完成。

## 配置与生成

典型流程是源目录与构建目录分离：

```bash
cmake -S . -B build
cmake --build build
```

`-S` 指定源码目录，`-B` 指定构建目录。配置阶段产出缓存与生成文件；构建阶段调用原生工具。多配置生成器（如 Visual Studio、Xcode）还要用 `--config Debug` 选择配置；单配置生成器通常在配置时用 `CMAKE_BUILD_TYPE` 决定。

`CMakeLists.txt` 的最小结构是声明最低版本、项目名和产物：

```cmake
cmake_minimum_required(VERSION 3.20)
project(hello LANGUAGES CXX)
add_executable(hello main.cpp)
```

## 目标模型

现代 CMake 的核心是 target（目标）：可执行文件、库、对象库都是 target。源文件、包含目录、编译定义、编译特性与链接库都挂在 target 上：

```cmake
add_library(common STATIC common.cpp)
target_include_directories(common PUBLIC include)
target_compile_features(common PUBLIC cxx_std_20)

add_executable(app main.cpp)
target_link_libraries(app PRIVATE common)
```

`PUBLIC`、`PRIVATE`、`INTERFACE` 决定使用要求是否传递给下游：`PUBLIC` 同时用于本目标与依赖它的目标，`PRIVATE` 只用于本目标，`INTERFACE` 只传递给下游。这样库的消费者不必手工补头文件路径或宏定义。

## 常见错误

- 在源码目录里直接构建，生成文件污染工作区；应使用独立 build 目录。
- 继续使用 `cmake_minimum_required(VERSION 2.8)` 之类过时版本，与现代 target 语义和策略不匹配。
- 用全局 `include_directories()`、`link_directories()` 代替 target 级使用要求，导致依赖关系不可见。
- 用 `file(GLOB ...)` 收集源文件；新增文件不会自动触发重新配置，构建系统可能漏编。
- 把绝对路径、本机用户名、编译器路径硬编码进 `CMakeLists.txt`。
- 在构建脚本里联网下载依赖却不做校验与锁定，破坏可重复构建。

## 参考资料

- CMake 官方教程：https://cmake.org/cmake/help/latest/guide/tutorial/
- CMake 构建系统手册：https://cmake.org/cmake/help/latest/manual/cmake-buildsystem.7.html
