---
name: java-coding-standards
display_name: 阿里巴巴 Java 开发规范（P3C）
display_name_en: Alibaba Java Coding Guidelines (P3C)
description: 依据阿里巴巴 Java 开发手册（黄山版）与 P3C 规则集，指导 Java 代码编写、代码评审、重构与规范检查。触发词：Java 规范、阿里规约、P3C、代码评审、检查代码风格、Java 代码质量。
description_zh: 基于《Java 开发手册（黄山版）》和 P3C 规则集，为 Java 代码生成、评审、重构与规范检查提供权威条款依据和可执行的检查流程。
description_en: Apply the Alibaba Java Coding Guidelines (Huangshan edition) and P3C rules to Java code generation, review, refactoring, and style checks.
examples_zh:
- "按阿里巴巴 Java 开发规范评审这段 Java 代码，输出强制级问题清单"
- "生成一个符合 P3C 规约的 Service 接口与实现类"
- "检查这个 Java 项目里有哪些强制级违规，并给出修改示例"
examples_en:
- "Review this Java code against Alibaba Java coding standards and list mandatory violations"
- "Generate a Service interface and implementation that comply with P3C rules"
- "Scan this Java project for mandatory-level violations with fix examples"
version: 1.0.0
author: 卡尔
agent_created: true
allowed-tools: Read, Grep, Glob, Bash, Write, Edit
---

# 阿里巴巴 Java 开发规范（P3C）

## 技能定位

把《Java 开发手册（黄山版）》的七大类规约和 P3C 的 57 条 PMD 自动检查规则，转化为「写代码时有约束、评审时有条款、检查时有清单」的可执行知识。

规约分三级，执行时必须区分，不得混用：

- **【强制】**：必须遵守；违反即视为缺陷，评审中不可放行。
- **【推荐】**：强烈建议遵守；不遵守需要给出理由。
- **【参考】**：按需采用，不作为阻断依据。

核心原则：条款原文高于经验判断。引用规约时必须给出章节与条款级别，禁止臆造条款编号或把工具告警冒充手册条款。

## 工作流

### 第 1 步：判定任务类型

| 任务类型 | 典型说法 | 处理方式 |
| --- | --- | --- |
| 代码生成 | 写一个符合规范的 Controller / Service / DAO | 先列约束，再写代码，最后按清单自检 |
| 代码评审 | 帮我评审这段代码 / 看看有没有违规 | 逐条扫描清单，输出带条款定位的问题列表 |
| 规则问答 | 线程池为什么不能用 Executors | 引用原文条款、说明与正反例作答 |
| 自动检查配置 | 给项目配 P3C / PMD 规则 | 引用 PMD 规则清单，给出规则名与优先级 |

### 第 2 步：按需加载参考文件

不要一次加载全部资料。先读 `@references/handbook-index.md` 确定章节，再按任务加载：

| 资料 | 用途 | 引用路径 |
| --- | --- | --- |
| 手册总索引 | 章节划分、级别说明、检索方法 | `@references/handbook-index.md` |
| 编程规约 | 命名、常量、格式、OOP、日期、集合、并发、控制、注释、前后端、其他 | `@references/handbook-01-programming.md` |
| 异常日志 | 错误码、异常处理、日志规约 | `@references/handbook-02-exception-log.md` |
| 单元测试 | 测试编写原则 | `@references/handbook-03-unit-test.md` |
| 安全规约 | 鉴权、参数校验、敏感信息 | `@references/handbook-04-security.md` |
| MySQL 数据库 | 建表、索引、SQL、ORM 映射 | `@references/handbook-05-mysql.md` |
| 工程结构 | 应用分层、二方库依赖、服务器 | `@references/handbook-06-structure.md` |
| 设计规约 | 类设计、方法设计、架构约束 | `@references/handbook-07-design.md` |
| PMD 规则清单 | 57 条自动检查规则、优先级、违例提示 | `@references/pmd-rules.md` |
| 评审清单 | 高频问题速查表 | `@references/review-checklist.md` |

检索长文件时用 Grep 按 `【强制】`、章节名或关键词（如「线程池」「魔法值」「事务」）定位，避免全量读入。

### 第 3 步：执行任务

**生成代码**：先把适用的强制条款转成约束列表，例如「Service/DAO 用接口 + Impl 实现」「线程池用 ThreadPoolExecutor 显式创建」「POJO 布尔字段不加 is 前缀」，再写代码。生成后逐项自检。

**评审代码**：按 `@references/review-checklist.md` 的顺序扫描，每一条问题输出：条款级别 + 章节定位 + 文件行号 + 问题描述 + 修改建议 + 正例代码。报告结构参照 `@templates/review-report.md`。按 Blocker / Critical / Major 排序，先报强制级。

**自动检查**：对 Java 源码运行轻量静态检查作为辅助：

```bash
python scripts/check_java_style.py <文件或目录路径>
```

脚本只覆盖高置信、可用正则判定的规则（命名、缩进、行宽、线程池创建、System.out、finally return、select 星号等），用于快速初筛。它的结论必须经过人工确认；通过脚本不等于符合全部规约， tooling 的完整规则见 `@references/pmd-rules.md`。

**规则问答**：先给结论，再给手册原文中的「说明 / 正例 / 反例」，最后说明为什么不遵守会带来什么问题。手册没有覆盖的问题，明确标注「手册未涉及，以下为工程实践建议」。

### 第 4 步：输出与复核

- 评审报告必须区分「违反手册条款」和「工程实践建议」两类，不得混淆。
- 每条问题给出可直接替换的修改示例，而不是只说「不符合规范」。
- 说明修改后可能的影响（例如序列化兼容性、框架反射行为、数据库映射）。
- 结尾给出「强制级问题数 / 推荐级问题数 / 参考级问题数」统计。

## 边界与注意事项

- 中文版以黄山版 PDF 为准；仓库中的 p3c-gitbook Markdown 属于 1.3.1 旧版，仅作补充，不作为条款依据。
- 不得把【推荐】或【参考】条款升级为阻断项，除非用户明确要求更严格的标准。
- 检查脚本可能产生误报（例如注释中的代码示例），输出前需结合上下文判断。
- 涉及安全规约时，同时检查鉴权、越权、敏感信息脱敏与参数校验，不只做格式检查。
- 原文 PDF 收录在 `assets/`，需要核对原始排版或截图时可直接引用。

## 资源清单

- `references/`：黄山版手册七章全文 + PMD 规则清单 + 评审速查表
- `scripts/check_java_style.py`：轻量静态检查脚本（Python 3，无第三方依赖）
- `templates/review-report.md`：规范评审报告模板
- `assets/Alibaba-Java-Development-Manual-Huangshan.pdf`：原始手册，用于逐字核对
- `NOTICE.md`：内容来源、许可证与署名说明
