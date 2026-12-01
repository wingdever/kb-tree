---
description: "grep, sed, awk, cut, sort, uniq and pipeline composition."
描述: "grep、sed、awk、cut、sort、uniq 与管道组合。"
name: "Linux Text Processing Commands"
名称: "Linux 文本处理命令"
---

# Linux 文本处理命令

## 定义

Linux Shell 文本处理命令把“逐行读取、匹配、变换、汇总”拆成小工具，用管道组合。它们的共同模型是标准输入/输出与退出状态；每个工具只做一件事，复杂任务靠管道与脚本编排。

## 常用工具

- **grep**：按行匹配正则，`-E` 扩展正则、`-v` 反选、`-r` 递归、`-n` 行号、`-o` 只输出匹配段。匹配到返回 0，没匹配返回 1，错误返回 2；脚本里要区分“没找到”和“执行失败”。
- **sed**：流式编辑，`s/old/new/g` 替换、`/pattern/d` 删除、`-i` 原地修改。`-i` 会直接改文件，先备份或用 `-i.bak`。
- **awk**：按记录与字段处理，`-F` 指定分隔符，`$1` 到 `$NF` 是字段，`NR` 行号、`NF` 字段数；`pattern {action}` 做过滤与汇总。适合列求和、分组统计、格式化输出。
- **cut**：按字符/字节/字段切列，`-d` 分隔符、`-f` 字段号；它不理解引号与转义，复杂 CSV 要用专门解析器。
- **sort**：按行排序，`-n` 数值、`-r` 逆序、`-k` 指定键、`-t` 分隔符；`sort -n` 与 `sort -g` 对科学计数法行为不同。
- **uniq**：只处理相邻重复行，通常先 `sort` 再 `uniq -c` 统计；`uniq -u` 只输出唯一行。
- **tr**：字符级替换/删除，不能处理多字符字符串。
- **xargs**：把标准输入变成命令行参数，`-0` 配合 `find -print0` 处理含空格文件名；默认按空白拆分，文件名有空格会出错。

## 管道与安全

管道 `|` 把前一个命令的标准输出接到后一个的标准输入；`tee` 同时写文件与屏幕。`set -o pipefail` 让管道中任一命令失败就返回非零。处理不可信文件名时用 `find ... -print0 | xargs -0`，不要用 `for f in $(ls)`；解析 CSV/JSON 不要用 `cut`/`awk` 硬切，字段里可能有分隔符。

## 边界

这些工具面向行与字段，不适合嵌套结构、二进制、超大单行文件。正则引擎有回溯，复杂模式可能慢；`grep -P` 的 PCRE 与 `-E` 的 POSIX ERE 语法不同。`sed -i` 不是原子写，断电可能留下半截文件；关键文件要先复制。

## 参考资料

- GNU grep 手册：https://www.gnu.org/software/grep/manual/
- GNU sed 手册：https://www.gnu.org/software/sed/manual/
- GNU awk 手册：https://www.gnu.org/software/gawk/manual/
- GNU coreutils：https://www.gnu.org/software/coreutils/manual/
