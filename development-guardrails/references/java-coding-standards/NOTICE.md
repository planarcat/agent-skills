# 来源与许可说明

本技能的内容整理自 Alibaba P3C 开源项目：

- 项目地址：https://github.com/alibaba/p3c
- 规约依据：《Java 开发手册（黄山版）》，2022-02-03 发布
- 许可证：Apache License 2.0（见 `LICENSE` 文件）

## 包含内容

- `assets/Alibaba-Java-Development-Manual-Huangshan.pdf`：仓库原始 PDF，逐字引用时以该文件为准。
- `references/handbook-*.md`：从上述 PDF 提取并按章整理的文本，保留原有条款编号、级别、说明与正反例。
- `references/pmd-rules.md`：从 `p3c-pmd/src/main/resources/rulesets/` 与 `messages.xml` 提取的 57 条 PMD 规则清单。
- `references/review-checklist.md`、`scripts/`、`templates/`：基于上述资料编写的检查清单、脚本与模板。

## 使用限制

- 内容用于开发辅助与代码质量改进，不代表阿里巴巴官方立场。
- 引用条款时请注明出处《Java 开发手册（黄山版）》；分发原始 PDF 时保留 Apache 2.0 许可声明。
- 自动检查脚本仅覆盖部分可用文本规则判定的条款，不能替代完整 PMD 扫描或人工评审。
