---
description: "A statically typed language with object orientation, generics and resource management."
描述: "支持面向对象、泛型与资源管理的静态类型系统语言。"
name: "C++ Programming Language"
名称: "C++"
---

# C++

## 定义

C++ 是在 C 之上发展出的多范式编程语言：既保留贴近硬件的对象模型与手动内存控制，又提供类、继承、虚函数、模板、异常、RAII 与标准库。它不是“带类的 C”，也不是“更安全的 C”；它的核心是零开销抽象与程序员对生命周期的显式控制。

## 对象模型

- **类与访问控制**：`class` 默认私有，`struct` 默认公有；构造/析构顺序为基类 → 成员 → 派生类，销毁相反。
- **继承与多态**：虚函数通过虚表实现动态绑定；基类析构函数应声明 `virtual`，否则通过基类指针删除派生对象时不会调用派生析构，资源泄漏。
- **RAII**：资源在构造函数获取、析构函数释放；智能指针、文件、锁、网络连接都靠作用域管理生命周期。
- **模板**：编译期生成具体类型代码，支持泛型容器与算法；模板错误信息长，概念约束（C++20 concepts）可改善诊断。
- **值语义与引用语义**：对象默认按值复制；拷贝构造/赋值/移动构造决定复制成本，移动语义把资源“偷”过来而不是深拷贝。

## 标准库

`std::vector` 连续存储、随机访问快；`std::string` 管理字符缓冲区；`std::map`/`std::unordered_map` 分别是有序树与哈希表；`std::unique_ptr`/`std::shared_ptr` 表达独占与共享所有权；`std::algorithm` 提供排序、查找、变换。STL 的迭代器与算法把容器和操作解耦。

## 边界

C++ 不自动保证内存安全：悬空指针、越界、迭代器失效、数据竞争、未定义行为仍会发生。RAII 能管资源，不管逻辑生命周期；移动后对象处于有效但未指定状态，不能继续假设旧值。模板与虚函数有编译期/运行时开销，但通常可预测；不要用“零开销”当借口忽略可读性与正确性。

## 参考资料

- ISO C++ 官方：https://isocpp.org/
- cppreference, C++：https://en.cppreference.com/w/cpp
- C++ Core Guidelines：https://isocpp.github.io/CppCoreGuidelines/
