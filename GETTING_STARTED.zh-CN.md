# Ynifed — 入门指南

本指南介绍决策档案、YNI 图语言和契约证明原型。

## 1. 了解三个独立工具

Ynifed 包含三个职责和边界各不相同的组件：

1. **Decision Archive：**基于 Python/SQLite 的工程决策版本化档案。
2. **YNI v1：**基于 C11 的语言，用于描述仓库身份和类型化关系，并提供验证与有界图追踪。
3. **Ynifed-Core：**面向受限函数子集的 alpha 编译器和契约检查原型。

这三个组件并不共享同一种执行模型。YNI 不会获取远程代码，也不会修改 Git 托管平台。证明原型不是通用编程语言。

## 2. 环境要求与安装

需要 Python 3.10 或更高版本。

~~~sh
python -m pip install -e .
~~~

可选 SMT solver 支持：

~~~sh
python -m pip install -e ".[proof]"
~~~

## 3. 记录并查看决策

~~~sh
ynifed capture "Use a bounded allocator" --project Duck --emotion uncertainty
ynifed timeline --project Duck
ynifed audit verify
~~~

档案支持修订历史、结构化导出和追加式 SHA-256 审计链。该链用于关联记录完整性，不是数字签名。

## 4. 验证 YNI 图清单

构建并测试原生组件：

~~~sh
make -C native test
~~~

生成原生二进制文件后，验证并追踪示例清单：

~~~sh
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni duck pytyliki 2
~~~

追踪操作只沿清单中声明的图关系进行，并遵守指定的深度上限。它不会检查被引用仓库的源代码。

## 5. 尝试证明原型

~~~sh
ynifedc prove path/to/module.ynf --target-bits 64 --timeout-ms 5000 --json
~~~

alpha 原型只接受受限语法子集：模块声明、纯标量函数、整数和布尔类型、requires、ensures、old、直线证明体、类型化局部绑定、assertions 和 returns。

结果含义：
- PROVEN：求解器在生成的假设下证明了该义务。
- REFUTED：求解器找到了反例。
- UNKNOWN：未能确定结果，例如超时或求解器不可用。

只有 PROVEN 能通过严格门禁。报告不是可独立验证的证明证书。

## 6. 构建原生契约库

~~~sh
cmake -S . -B build
cmake --build build --parallel
ctest --test-dir build --output-on-failure
~~~

请参阅 [Decision Archive 指南](docs/user_guide.md)、[YNI v1 语言](docs/yni_language_v1.md)、[Proof Engine](docs/PROOF_ENGINE.md)和[架构](docs/architecture.md)。

## 首次贡献检查清单

保持档案 schema、生命周期转换、YNI 语法和证明语义稳定。增加回归测试；对于不支持的语法应明确拒绝，不要擅自赋予推测性语义。
