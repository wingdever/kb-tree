---
description: "A GNU Make rule file that decides rebuilds from dependencies and timestamps."
描述: "GNU Make 的规则文件，按依赖与时间戳决定重建。"
name: "Makefile"
名称: "Makefile"
---

# Makefile

## 定义

Makefile 是构建系统 GNU Make 读取的规则文件。它声明目标、依赖与命令，Make 据此构造依赖图，并在目标缺失或比依赖旧时执行对应命令。它是最常见的增量构建入口之一，常用于 C/C++ 项目、代码生成与任务编排。

## 规则与依赖

一条规则的基本形态是：

```make
target: prerequisites
	recipe
```

命令行必须以 Tab 开头。Make 先检查目标是否存在、依赖是否比目标新；需要重建时执行 recipe。默认执行第一个目标，也可以用 `make target` 指定。

自动变量减少重复：

- `$@`：当前目标名；
- `$<`：第一个依赖；
- `$^`：全部依赖；
- `$?`：比目标新的依赖；
- `$*`：模式规则中的词干。

`.PHONY` 用来声明不产出同名文件的伪目标，避免目录里恰好存在同名文件时跳过执行：

```make
.PHONY: clean test
clean:
	rm -rf build
```

## 变量与函数

`=` 是递归展开，使用时才求值；`:=` 是立即展开，定义时就求值；`?=` 只在变量未定义时赋值；`+=` 追加。变量用 `$(NAME)` 引用。

常用函数包括 `wildcard`、`patsubst`、`foreach`、`shell`。`shell` 会在解析阶段执行命令，容易引入副作用与不可重复性，应谨慎使用。

## 增量构建

Make 的增量判断主要靠文件修改时间，不是内容哈希。它不天然知道源文件包含了哪些头文件；头文件改动后，旧目标文件可能不重建。C/C++ 项目通常让编译器生成依赖文件：

```make
CFLAGS += -MMD -MP
-include $(OBJS:.o=.d)
```

并行构建用 `make -jN`；有共享临时文件或全局副作用的规则要加 `.NOTPARALLEL` 或显式依赖。构建失败留下半成品时，可用 `.DELETE_ON_ERROR` 删除不完整目标。

## 常见错误

- recipe 行用空格而不是 Tab。
- 伪目标没声明 `.PHONY`，被同名文件挡住。
- 只写源文件依赖，不写头文件依赖，增量构建产生陈旧对象。
- 在 recipe 里 `cd` 到别的目录再相对取文件，路径随调用位置漂移。
- 把密钥、主机名、个人路径写进 Makefile 或命令行回显。

## 参考资料

- GNU Make 官方手册：https://www.gnu.org/software/make/manual/make.html
