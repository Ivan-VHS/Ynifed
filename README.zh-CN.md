# Ynifed

![Ynifed — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** 本项目采用统一的作品集视觉外壳，同时保留 Ynifed 决策档案、联邦契约与类型化数据边界。[作品集品牌规范](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md)。

![Ivan-VHS](assets/ivan-vhs-brand.svg)

**工程决策档案、YNI 仓库图语言以及契约证明编译器原型。**

Ynifed 将三个相互关联但边界独立的工具整合在一起：用于保存版本化工程决策的 Python 档案、用于描述仓库身份和关系的 C11 语言，以及用于检查受支持函数契约的 alpha 编译器原型。

[![CI](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/ci.yml)
[![Native C11 hardening](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/native-c11-hardening.yml)
[![Native function access](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/Ynifed/actions/workflows/function-access-c.yml)

## 桌面应用

[**下载 Ynifed Workbench — Windows x64**](https://github.com/Ivan-VHS/Ynifed/releases)

桌面应用可记录决策、显示 SQLite 时间顺序档案、查看修订历史，并通过乐观版本检查保存修改。数据保存在本地应用数据目录中；此版本不会与服务器同步。版本标签（v*）会将 Ynifed-Workbench-windows-x64.zip 附加到 GitHub Release。

从源码启动：python desktop/ynifed_desktop.py。

## 组件

| 组件 | 目的 | 实现 |
|---|---|---|
| Decision Archive | 保存决策、备选方案、上下文、生命周期和来源引用 | 使用 SQLite 持久化和版本化导出的 Python 包 |
| YNI v1 | 描述仓库身份和类型化关系；验证并有界追踪图 | C11 lexer、parser、validator 和只读 tracer |
| Ynifed-Core | 解析受支持的 .ynf 子集并检查函数契约 | Python 前端和证明引擎；可选 Z3 adapter |

这些组件不共享同一种执行模型。档案不是编译器 runtime。YNI 不会获取仓库内容，不会向 Git 托管平台进行身份验证，不会加载其他项目代码，也不会修改远程仓库。

## 安装

**要求：**Python 3.10 或更高版本。

~~~sh
python -m pip install -e .
~~~

安装可选 SMT 证明依赖：

~~~sh
python -m pip install -e ".[proof]"
~~~

软件包提供两个命令行入口：

- ynifed — 决策档案 CLI。
- ynifedc — Ynifed-Core 证明原型。

## 使用决策档案

记录决策、查看项目时间线并验证本地审计链：

~~~sh
ynifed capture "Use a bounded allocator" --project DAK --emotion uncertainty
ynifed timeline --project DAK
ynifed audit verify
~~~

档案支持结构化导出、修订历史、EVSP 序列化和追加式 SHA-256 审计链。该链用于关联记录完整性，不是数字签名。

## 验证 YNI 清单

构建并运行原生 C11 测试：

~~~sh
make -C native test
~~~

构建原生二进制文件后，验证并追踪仓库中提供的 federation 清单：

~~~sh
native/build/ynifed-native validate language/examples/ivan-vhs-federation.yni
native/build/ynifed-native trace language/examples/ivan-vhs-federation.yni dak pytyliki 2
~~~

YNI 根据声明的图关系进行追踪，并限制路径深度。它不会检查所引用仓库的源代码，也不会执行远程仓库操作。

## 检查 Ynifed-Core 模块

~~~sh
ynifedc prove path/to/module.ynf --target-bits 64 --timeout-ms 5000 --json
~~~

alpha 原型只接受受限源语言子集：模块声明、纯标量函数、整数和布尔类型、requires、ensures、old、直线证明体、类型化局部绑定、assertions 和 returns。遇到不支持的语法会拒绝，而不是猜测其语义。

| 结果 | 含义 |
|---|---|
| PROVEN | 求解器在生成的假设下证明了该义务 |
| REFUTED | 求解器发现了反例 |
| UNKNOWN | 未能确定结果，包括超时或求解器不可用 |

只有 PROVEN 能通过严格门禁。报告将结果与源文件哈希和证明配置绑定；它不是可独立验证的证明证书。

## 原生构建

根目录 CMake 项目配置原生契约库：

~~~sh
cmake -S . -B build
cmake --build build --parallel
ctest --test-dir build --output-on-failure
~~~

YNI 的主要测试入口仍是 make -C native test。

## 架构与文档

- [Ynifed-Core 规范](docs/YNIFED_CORE_SPEC_V0_1.md)
- [证明引擎](docs/PROOF_ENGINE.md)
- [编译器引导路线图](docs/BOOTSTRAP_ROADMAP.md)
- [YNI v1 语言](docs/yni_language_v1.md)
- [原生联邦架构](docs/native_federation_architecture.md)
- [决策档案指南](docs/user_guide.md)
- [档案 API 参考](docs/api_reference.md)
- [架构与边界](docs/architecture.md)
- [文档索引](docs/README.md)

Ynifed 使用 [MIT License](LICENSE) 发布。修改相关组件时，请保持档案格式、生命周期语义、图验证、YNI 语法和证明行为稳定。

## 共享视觉系统

本仓库采用 [IVHS Triad 22 色彩系统](design-system/IVHS_COLOR_SYSTEM_V1.md)。验证规范 22 色 token 契约：

~~~sh
python design-system/validate_palette.py
~~~

## Ivan-VHS 品牌标准

本仓库遵循 [Ivan-VHS 品牌标准](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_BRAND_STANDARD_V1.md)中的出版方标识规范。产品身份、项目范围和技术成熟度始终优先。

## 新手资源

- [入门指南](GETTING_STARTED.zh-CN.md)
- [常见问题](FAQ.zh-CN.md)
