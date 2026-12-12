# Agent Skills（通用库）

> 面向 AI 辅助软件开发的**通用** Skills 集合：方案（讨论—执行—锁定）、开发质量、测试、知识沉淀、改动记录、提交。
>
> **公司专有技能不在本库** —— 灵创那套（TAPD / CNB / 日报 / 需求拆解 / 分支流水线）在另一个仓库 **`lingchuang-skills`**（cnb.cool）。两库装进**同一个**工具技能目录，但**各有各的入口**：本库的 `playbook`（`技能地图`）只路由本库技能，公司库有它自己的 `lc-playbook`（`灵创入口`）。

## 最短路径（先看这个）

**已经在用的机器**：什么都不用做。技能装好后工具会自己发现，直接说话触发即可。

**不知道该用哪个技能**：读入口技能 **`playbook`**。它是技能地图 + 流程路由——按你现在处在哪一步（需求/方案/执行/锁定/汇报），把你指到对应的执行技能。**它不替代任何执行技能，只负责带路。**

**换机器 / 换工具**：克隆仓库，把每个技能目录软链进工具的技能目录（本库**不提供安装脚本**，一条循环命令就够）：

```bash
mkdir -p ~/.claude/skills            # 技能目录必须已存在；Claude Code / Cursor / Codex 都兼容读它
git clone https://github.com/planarcat/agent-skills ~/agent-skills
cd ~/agent-skills
for d in */; do [ -f "${d}SKILL.md" ] && ln -s "$PWD/${d%/}" ~/.claude/skills/"${d%/}"; done

# 公司技能在另一个仓库，同样克隆后软链（它有自己的入口 `灵创入口`）
git clone https://cnb.cool/planarcat/lingchuang-skills ~/lingchuang-skills
cd ~/lingchuang-skills
for d in */; do [ -f "${d}SKILL.md" ] && ln -s "$PWD/${d%/}" ~/.claude/skills/"${d%/}"; done
```

只想要几个技能：把循环换成逐个 `ln -s` 点名即可。用拷贝代替软链也行（`cp -R`），代价是每次 `git pull` 后要重新拷。

**一条铁律**：别把仓库整个 clone 到技能目录里面。工具只往下扫一层，只认 `<技能目录>/<技能名>/SKILL.md`；多套一层就扫不到——所以才有上面"逐技能软链"这一步。

**一条稳定性铁律**：`playbook` 这个入口名**永不改**（改名 = agent 从原来的位置进不来）。技能可以随时增改内容，但改名/移动/删除要同步两处：`playbook` 的地图、本 README。

### 向用户交付：内容多就落盘，落盘就打开（2026-11-24 口径）

所有技能共守一条铁律，本体在 `development-guardrails`（开发中规范）的 **Part E**：agent 向你输出时，**内容长**（对话里要翻屏、大表格、多段代码）、或属于**你要复制到别处用的成品**（贴 TAPD / 飞书 / IM、提交说明、提示词、命令清单）→ **必须写成文档并自动打开**，对话里只留结论与路径。

- 技能本来就有正式产物的（日报落稿、需求拆解、审查清单、测试报告…），文档就是那份产物，写完打开，不另存第二份。
- 没有固定落点的，落工作区配置 `paths.outputDocs`（缺键时 agent 会带建议问一次并写回，每个工作区只问一次）。
- 代码审查 / 发布预检报告有专门落点键 `paths.codeReview` / `paths.releasePreflight`（值＝目录模板，可含 `<需求段>`；文件名按 `layout.specFile` 规范生成）：各技能只从配置读，不在技能里写死路径与文件名。
- 各技能的「输出 / 汇报 / 交付」步骤都已接上；几行能说清的短回答与规定死的短回执不受影响。
- **没加载任何技能的普通对话**：只能靠常驻规则——可粘贴的片段在 Part E 的 E.5，贴进工作区 `AGENTS.md` 或工具全局规则即可。
- 自动打开走系统默认应用：想让 `.md` 用顺手的编辑器打开，把 `.md` 的默认应用设成 Obsidian / VS Code / Typora。

### 各工具的技能目录

| 工具 | 目录 | 备注 |
|:---|:---|:---|
| Claude Code | `~/.claude/skills/<技能名>/SKILL.md` | 也支持项目级 `.claude/skills/`；**支持软链接**（目录里放快捷方式即可） |
| Cursor | `~/.cursor/skills/`、`~/.agents/skills/` | 官方说明**兼容读** `~/.claude/skills/`、`~/.codex/skills/` |
| Codex | `~/.codex/skills/` | — |
| WorkBuddy | `~/.workbuddy/skills/` | — |

**所以装一次就够**：装进 `~/.claude/skills/`，Claude Code / Cursor / Codex 三家都会读到（后两者会兼容扫描 Claude 目录）。不必给每个工具各装一份。

**装完要重启那个工具**才生效——技能名和描述是启动时读入的，之后改描述也要重启；只改正文不用重启。Claude Code 里用 `/skills` 可以确认是否已加载。

### 把某个技能带到别处

**入口 `playbook` 只是索引，不是依赖**——地图指向技能，技能不反向依赖 `playbook`，也不依赖别的技能的文件。所以**任意单个技能都可以被单独拷走直接使用**：

```bash
cp -R full-code-review ~/export/     # 连同它自己的 references/、scripts/ 一起拷，产物是普通文件夹
tar -czf skills.tar.gz -C ~/export . # 离线 / 打包给别人
```

丢到任何工具的技能目录里都能用，不需要仓库在场。**不装 `playbook`** 就按各技能自己的触发词直接唤起，完全够用。

**自包含性提醒**：技能目录不写跳出自身的相对路径；少数正文里有"规范源见 `<同仓库技能>/references/…`"这类**文档级指针**——同仓库（或同组）一起搬能解析，单搬一个时指针指空（不影响执行，按技能自带 `references/` 走）。唯一的已知软耦合在**公司库**：日报三件套共用一份规范源（`report-writer` 内），建议整组搬。

**工具不支持 Skill 机制时**：把技能正文（`SKILL.md` + `references/`）直接拷进该工具的规则文件 / 项目根目录的 `AGENTS.md`。

## 简介

本项目为 **Claude Code / Cursor** 提供一套 AI 协作技能（Skills），覆盖研发方案生命周期与开发质量流程：

| 阶段 | 技能 | 功能 |
|:---|:---|:---|
| 🧭 **入口** | `playbook` | **技能地图 + 流程路由**：按当前流程与状态把你指到执行技能；找不着北先读它 |
| 🧠 **方案** | `plan` | 方案全生命周期一个入口：讨论落盘 `Plans/` 生成待执行方案 → 逐 Phase 执行开发 → 核对闭环后归档；三阶段细则在技能内 `references/讨论·执行·锁定.md` |
| 📝 **提交** | `generate-commit` | 生成中文 commit message，**提交后先做「推送前核验」再推送**（核验四项：测试 / 变异 / 影响面 / 跳过清单；细则见技能内 `references/门禁核验.md`） |
| 🌿 **分支** | `create-requirement-branch` | 一条龙脚本（**由工作区配置 `脚本 › 建需求分支` 指定，技能不携带脚本**）一次跑完：建 `dev/{端前缀}{id后4位}-{标题截取}` + `to-test/…` 两条分支与 worktree（落点读工作区配置 `layout`）→ 装依赖 → 起本地服务（调工作区 `dev` 指令托管，端口=需求id后4位），agent 只调用不判断，产出物是**一行 `cd` 进入路径**；细则见技能内 `references/本地服务.md` |
| 🌿 **分支收尾** | `branch-merge-status` / `cleanup-requirement-branch` | 先**只读**盘点分支合入四类状态（已进生产 / 只进测试线 / 未合入 / **空壳分支**），再**只清「已进生产且非空壳」**的分支：本地开发分支 + 本地 To-test + 远程两者 + pm2 服务 + worktree 目录；清理脚本默认 dry-run，先列清单等你确认 |
| 🧩 **需求拆解** | `requirement-breakdown` | 开发前的需求理解 + **开工定级**：功能点 + 边界/歧义/待确认/验收标准，并按硬规则算出**档位 + 门禁清单 + 缺口清单**（六维评分 + 一票升级清单）；不改代码；细则见技能内 `references/定级规则.md` |
| 🔀 **冲突** | `resolve-merge-conflict` | 本地与远程冲突时：fetch 对照 + 手改修改分支；禁止合入对方/测试分支，禁止整树覆盖 |
| 🤖 **开发委派** | `ade-delegation`（原 `codex-developer-delegation`） | 调用方当产品经理、配置的 ADE 工具当开发者：**工具从工作区配置 `ade.tools` 读、顺序即优先级**（如 `[codex, pi]` 先 codex 不可用换 pi；只 `[pi]` 直接派 pi），每个工具的模型 / 思考强度也从配置读、不写死；非常简单的机械小改调用方直接做；全部工具不可用调用方自己接手。配置写法见技能内 `references/工作区配置手册.md` |
| 🎯 **一步到位** | `one-shot-delivery` | **一次授权跑完整条链**：需求要点与验收方式已定后，用户说「一步到位」→ 创建 TAPD（如无，tapd-requirement-writing）→ 创建需求分支（如无，create-requirement-branch）→ 开发（开发中规范，Java 走其中 Java 分支的阿里 P3C + ade-delegation）→ 启动本地服务器（配置 `devServers`）→ 视觉验收①（视觉路径记忆 + 类人视觉检查、测试或验收）→ 代码审查与修复循环（full-code-review 强制 L3，**主 agent 筛选后修、靠筛选收敛、上限 10 轮**）→ 视觉二次验收（验证修复无破坏）→ 推送（生成提交，**时机自主、次数不限、总结前必须推成**）→ 总结（总结工作）。只做编排与门禁，细则全按现有技能；只在门禁失败 / 待拍板 / 不收敛时停 | 说「一步到位 / 一次做完 / 不用问我做完为止 / 全程走完」 |
| ☕ **Java规范** | 已并入 `development-guardrails`（Java 分支 5b） | 阿里巴巴 Java 开发规范（P3C，黄山版）：写 Java 代码时由开发中规范指到 `references/java-coding-standards/`，按权威条款生成 / 评审 / 重构 / 检查；不再单列技能 |
| 🔍 **代码审查** | `full-code-review` | 智能分级审查（L0–L3）+ 改后收尾（影响面清单与回归方法，**用户提出才做**）；**子代理只审不代改，主代理按 `开发中规范` Part F 直接修低风险项**（补测试 / 注释 / 文档 / 不改行为的整理）（**6 维标准内置**：共用 4 维 + 分端 1 维，前端＝影响面与回归 / 后端＝数据一致性与接口契约；先判端再选维度，全栈或重档 6 个）；**改完自主按风险判要不要审，汇报必须写明是否按规范审查过**（第 33 轮）；**报告落点读工作区配置 `paths.codeReview`（目录模板 + `layout.specFile` 文件名规则，技能不写死），内置 HTML 模板支持勾选 / 评论 / 导出处理单 / 版本切换，一个落点一个文件** |
| 🖥️ **UI&UX审查** | `UI&UX审查`（目录 `ui-review-pipeline`） | UI&UX 界面审查，**两段式**：审查段产出**审查报告与优化清单**（有哪些问题 / file:line 定位 / 怎样改进）后**必停**；用户审查通过才进修复段（按批准范围修复 → 前后像素证据 → 逐页终验，改进后结果如何；4 个社区 skill 收编内置）；**清单与修复之间必然断连，未经批准不修**；**清单落 HTML 模板（版本切换 + 勾选评论 + 导出处理单），一份需求一份、默认最新** |
| 🧰 **HTML工具集** | `agent-html-skills` | 单文件 HTML 产物工具集（19 子技能，f-labs-io 收编，MIT）：原型 / 多方案对比 / 交互 playground / 脑图 / 架构图·ER 图·SVG / 数据浏览器 / 研究报告 / 幻灯片 / 时间线 / 测试清单 / 双向反馈（页面操作回传 agent，需 Node） |
| 🧭 **调出画面** | `visual-route-memory` | 视觉路径记忆（**只记手法不记结果**）：把进入状态、最短入口、模块 / 按钮 / 点击步骤、取证设置分层记到工作区 `Docs/视觉路径卡/`（索引 + 一画面一文件，按需只读命中的那个，不撑上下文），下次直接复用；载体不限浏览器 |
| 🧭 **浏览器自动化** | `ego-browser`（外部 CLI） | 本机 Chromium 外壳 + `ego-browser nodejs` 脚本驱动：先 `ego-browser skill` 读当版指南，一次脚本＝一个 TaskSpace，`snapshot()` 给 `@` 引用，取证用 `page.events()`（先 enable network/runtime）；用于一次性页面验收 / 排查取证 / 抓请求体；**不是 Playwright、不替代单测、不进 CI**；**新坑 / 新手法记工作区 `经验与记忆/`** |
| 🧪 **类人视觉检查、测试或验收** | `human-like-testing` | 有头浏览器像人一样自测验收：看页面→取证→定位→最小修复→重测；读工作区「测试环境卡」，证据链交付 |
| 🚀 **发布预检** | `release-preflight` | 上线前一次性总检查：① 再做一次全面代码审查（强制 L3、审待发布 diff）→ ② 视觉验证（先读 `视觉路径记忆`，按 `类人视觉检查、测试或验收` 视觉硬规则跑，无原型基准图不算视觉测试）→ ③ 完成工作区配置 `deployment` 的预部署事项（上线前后操作 / 权限 / 通知人群）；只检查、不代为发布，出《发布预检报告》并打开，结论三档；**报告落点读工作区配置 `paths.releasePreflight`（同款 HTML 模板），代码审查结论归 `paths.codeReview` 的新版本** |
| 📝 **总结** | `summarize-work` | **「总结」唯一入口**：一次挂载三类沉淀——日报素材（装了公司库 report-pipeline 才做）+ 知识沉淀 + API 快照（有接口调用才落），三路各自回执；不绑日报批次 |
| 🎯 **TAPD 需求** | `tapd-requirement-writing` | 在 TAPD 写/重整需求：五段式文案（问题/需求/功能变更/验收标准/备注）、按功能拆粒度、处理人规则、作废并入旧需求、正文内嵌图片 |

## 工作流概览

```
用户说"讨论方案"
       ↓
  ┌──────────┐
  │ 创建主题  │  ← 方案 · 讨论阶段
  │ 多轮讨论  │     记录每轮对话，生成 execution-plan.md
  └────┬─────┘
       │ 用户说"开始执行"
       ▼
  ┌──────────┐
  │ 逐 Phase  │  ← 方案 · 执行阶段
  │ 执行开发  │     产出 COMPLETED.md + UNEXECUTED.md
  └────┬─────┘
       │ 用户说"锁定主题"
       ▼
  ┌──────────┐
  │ 锁定归档  │  ← 方案 · 锁定阶段
  │ 不可修改  │     核对三份清单 → 精简摘要写入 未完成池/
  └────┬─────┘
       │ 下次讨论 → 新主题（不继承）
       ▼
     循环
```

## 项目结构

```
agent-skills/
├── plan/                         # 方案：讨论→执行→锁定（三阶段细则在 references/）
├── generate-commit/              # 生成 commit
├── create-requirement-branch/    # 创建分支（内附 references/本地服务.md：pm2 起服务细则）
├── branch-merge-status/          # 分支合入检查（只读：已进生产 / 只进测试 / 未合入 / 空壳分支四类）
├── cleanup-requirement-branch/   # 清理分支（只清已进生产且非空壳；脚本默认 dry-run）
├── requirement-breakdown/        # 需求拆解 + 开工定级（六维评分→档位→门禁清单→缺口清单）
├── knowledge-precipitation/      # 知识沉淀总入口（kb-skills 体系：~/kb/<slug>/ wiki）
├── initializing-kb/              # kb-skills：建知识库
├── ingesting-sources/            # kb-skills：外部素材落库
├── updating-related-pages/       # kb-skills：更新受影响页面
├── querying-the-wiki/            # kb-skills：以 wiki 答问
├── linting-the-wiki/             # kb-skills：知识库体检
├── capturing-takeaways/          # kb-skills：对话结论捞取（交互：提议→查重→确认；总结工作内容：自动落盘）
├── resolve-merge-conflict/       # 手动解决合并冲突（禁止覆盖）
├── summarize-work/               # 总结：日报素材 + 知识沉淀 + API 快照 三路条件挂载
├── record-change-log/            # 改动/问题沉淀：短记 Logs/ + 长记 Blogs/
├── record-development-blog/      # 兼容壳：已并入 record-change-log
├── development-guardrails/       # 开发中规范（含 Java 分支：references/java-coding-standards/ 阿里 P3C 黄山版）
├── ui-ux-redesign/               # 界面优化设计：UI/UX 诊断 → 方案 → 可视化原型（单文件 HTML）
├── change-advice/                # 修改建议（不改代码）
├── api-snapshot/                 # 接口快照：请求/响应落盘，供回归 diff 与 mock
├── test-case-authoring/          # 测试 Part A/B/C
├── human-like-testing/           # 类人视觉检查、测试或验收：像人一样自测验收（环境卡 + 证据链）
├── visual-route-memory/         # 视觉路径记忆：只记手法（进入状态 + 最短入口 + 取证设置），经验落工作区视觉路径卡，含 references/ 模板
├── impact-surface-audit/         # 最终影响面审计（强触发词）
├── ade-delegation/               # 开发委派：从工作区配置 ade.tools 按顺序选 ADE 工具（Codex/pi），模型与思考强度也读配置；含 references/工作区配置手册.md
├── one-shot-delivery/            # 一步到位交付：开发→起服务→视觉验收→审查筛选修复循环（上限10轮）→复验→推送→总结的编排与门禁
├── full-code-review/             # 代码审查：智能分级 L0–L3 + 影响面与回归（5 维标准内置）
├── ui-review-pipeline/           # UI&UX审查（目录技术名）：两段式流水线（4 个社区 skill 收编内置）
├── edithere/                     # 截图标注：EditHere 圈选反馈 → 改码 → 只刷受影响截图（Inginnng/EditHere 收编，含本机路径记录）
├── agent-html-skills/            # HTML工具集：19 个单文件 HTML 子技能（f-labs-io 收编）
├── report-pipeline/              # 日报：共享日报采集与共写
├── report-draft-filter/          # 日报：工作小结去噪分拣
├── report-writer/                # 日报：收口（内附规范源文档）
├── cnb-push-audit/               # 取数：CNB 仓库推送/提交核查
├── tapd-requirement-writing/     # TAPD：写/重整需求（文案结构 + 操作要点）
├── tapd-todo-query/              # 取数：TAPD 待办需求与状态核对
├── playbook/                     # 入口：技能地图 + 流程路由（名字固定不改）
└── README.md
```

各技能为独立目录下的 `SKILL.md`，零依赖，纯 Markdown 规范。

## 安装与使用

前提：已安装 [Claude Code](https://claude.ai/code)（或任一支持 Skills 的工具）。**别把仓库整个 clone 进技能目录**——工具只认 `<技能目录>/<技能名>/SKILL.md`，多套一层就扫不到，所以克隆到任意其它目录，再逐技能软链进去：

```bash
git clone https://github.com/planarcat/agent-skills.git ~/Documents/agent-skills
cd ~/Documents/agent-skills
mkdir -p ~/.claude/skills                                             # 目录必须先存在
for d in */; do [ -f "${d}SKILL.md" ] && ln -s "$PWD/${d%/}" ~/.claude/skills/"${d%/}"; done
ln -s "$PWD/plan" ~/.claude/skills/plan                               # 或点名装几个
```

装完的技能目录长这样（每个技能是指向仓库的快捷方式）：

```
~/.claude/skills/
├── playbook -> ~/Documents/agent-skills/playbook   # 入口：技能地图 + 流程路由
├── plan -> ~/Documents/agent-skills/plan
└── ...（其余技能）
```

> **软链 vs 拷贝**：软链模式下 `git pull` 后技能**立刻**是新版，不必重装；仓库**新增**技能时补一条 `ln -s`。拷贝（`cp -R <技能名> ~/.claude/skills/`）则每次 pull 后要重新拷。装完**重启工具**才生效——技能名和描述是启动时读入的，之后改描述也要重启；只改正文不用重启。

#### Cursor（全局约束 — 推荐）

Cursor **没有**全局 `.mdc` rule 目录（`~/.cursor/rules/` 不生效）。要让开发中规范在**所有项目**里始终生效，用 **User Rules**：

**1. 添加全局 User Rule（核心，必做）**

1. 打开 **Cursor Settings → Rules → User Rules** → **+ New → User Rule**
2. 名称填 `开发中规范`，内容粘贴：

```
改代码前：若本对话尚未 Read development-guardrails，必须先 Read 该 skill 再动手。

Part A（任何修改）：必要处补注释，自解释代码不注释，清理失效注释。
Part B（问题仍在 / 改完未修好 / 缺运行证据需调试）：先加静默埋点，复现结束只输出一份 [DEBUG:slug] REPORT，修完删除埋点。
Part F（已有审查结论要落地）：补测试 / 注释 / 文档 / 不改运行时行为的整理直接改，不问；改行为的仍先报后问。
```

User Rules 是纯文本、**始终注入每次对话**，不依赖 Agent 主动 Read skill。这是全局约束的唯一可靠方式。

**2. 安装全局 skill（可选，供 Read 时查细节）**

```powershell
# Windows — 任选或两个都装
Copy-Item -Recurse development-guardrails $env:USERPROFILE\.agents\skills\development-guardrails
Copy-Item -Recurse development-guardrails $env:USERPROFILE\.cursor\skills\development-guardrails
```

```bash
# macOS / Linux
cp -r development-guardrails ~/.agents/skills/development-guardrails
cp -r development-guardrails ~/.cursor/skills/development-guardrails
```

| 层级 | 位置 | 作用域 | 可靠性 |
|---|---|---|---|
| **User Rules** | Settings → Rules | 全局 | 最高；要求改代码前 **Read skill** |
| **Skill** | `~/.agents/skills/` 或 `~/.cursor/skills/` | 全局 | description 匹配 + **必须 Read 全文** 才生效 |

> **Skill vs User Rules**：User Rules 强制「先 Read skill」；skill 正文规定 Part A/B 具体做法。二者叠加，不能互相替代。

Claude Code 会自动发现并加载 `SKILL.md` 文件中定义的技能。技能由 YAML frontmatter 中的 `description` 字段触发。

### 触发方式

#### 1. 方案（plan）

三阶段共用一个技能，按触发词分流（细则在 `plan/references/` 下）：

**讨论**（`references/讨论.md`）——说出以下任一关键词即可触发：

- "讨论方案"、"讨论计划"、"设计一个方案"
- "设计方案"、"制定方案"、"做个方案"
- "规划一下"、"先聊聊怎么做"
- 任何表达"在动手之前先聊清楚怎么做"的意图

**执行**（`references/执行.md`）——说出以下任一关键词，且 `Plans/` 存在含 `execution-plan.md` 的未归档主题：

- "开始执行"、"执行方案"、"开始开发"
- "按方案做"、"开工"、"动手吧"、"implement"

> **默认只执行 Phase 1**。后续 Phase 会自动移入 `UNEXECUTED.md` 的"计划在未来版本加入"章节。用户可通过"执行全部 Phase"等指令覆盖此默认行为。

**锁定**（`references/锁定.md`）——只有明确表达锁定意图才会触发，例如：

- "锁定主题"
- "把这个主题锁定"
- "现在锁吧"
- "确认锁定当前主题"

锁定后会将主题文件夹 **移入 `Plans/归档/`**（保持原名，不创建 `STATUS.md`），并将 `UNEXECUTED.md` 精简写入 `Plans/未完成池/`。

#### 4. 生成 Commit（generate-commit）

说出以下任一关键词即可触发：

- "生成 commit"、"生成提交"、"创建 commit"
- "写 commit"、"帮我 commit"、"commit 一下"

#### 5. 创建分支（create-requirement-branch）

说出以下任一关键词即可触发：

- "创建分支"、"创建新需求分支"、"开需求分支"、"新建需求分支"
- "从主分支拉个需求分支"
- "用 worktree 并行"、"当前分支还在做别的，另开一条线"

从远程主分支（主分支名可读当前 Git 仓根的 `AGENT.md` / `CLAUDE.md`）创建需求分支，命名规范 `{id后4位}-{标题截取}（{id}）`（例：`2792-效果图与转平台能力流程重构（1002792）`），worktree 目录与分支同形。**上游必须是该分支自己**，绝不能跟踪主分支。

当前分支正忙或要并行时：用 **Git Worktree** 在旁路目录建分支，不碰原工作区；再用**你惯用的工具**打开该目录（Cursor / VS Code / JB / 命令行型 Agent 都行，见技能正文「跨工具怎么做」）。仅当用户明确「不用 worktree」且工作区允许时，才在本仓 in-place 切换。

**产出物：分支 + worktree 目录 + 一行进入路径**（例：`cd ./Apps/2792-效果图与转平台能力流程重构（1002792）`）。worktree 位置按序判断：仓库文档（含**仓外工作区根**）约定 → 先 `ls` 仓根父目录、跟已存在的兄弟需求目录同形（建在 `<仓根父目录>/<分支名>`）→ 兜底 `<原仓父目录>/<分支名>`。不建进仓内应用目录（monorepo 的 `apps/*` 会把它当工作区包）。

**建完即跑 `pnpm install`（2026-09-22 用户口径：速度优先）**：在新建工作目录（in-place 则为本仓根）直接执行；不预检依赖、不检测是否完成、装完不验证——报错才处理。除建分支必需的 git 操作与这条安装命令外，不做任何额外检测（不校验上游、不复核 worktree、不找启动命令）。

**开发规范：自动推送是硬性要求、不是建议（2026-11-13 口径）：commit 照常，闭环即必须推，不问要不要推、不设次数上限。** 任务/阶段做完照常本地 `git commit`；**形成较完整功能后**由 agent 自行判定，先做「推送前核验」→ 通过后合入本地 **To-test** → **更新本地 test 分支并把 To-test 真实合入本地 test 分支（不推 test 远程）** → 合入完成后才**推 To-test**；**dev 照常推、不受该步约束**（不问要不要推）。**闭环必须推、不设次数上限**，由 agent 自行判定时机；攒推 / 等口令 / 建议用户推一律禁止。细则见 `generate-commit` 的「自动推送时机」。**主分支 / 测试分支禁止直推**（只允许 PR/MR）、**不 `--force`**；仓库文档另有规定按文档走。落地在 `playbook`（开发规范）、`plan`（执行阶段收尾）、`generate-commit`（推送规则）、`create-requirement-branch`（分支用途）。

**建完下一步：需求拆解（`requirement-breakdown`）。** 拆功能点 + 边界/歧义/待确认/验收标准，并**按硬规则算出开工档位**（六维评分 + 一票升级清单 → 档位 + 门禁清单 + **缺口清单**），一次端给你过目放行；不改代码。建完分支也可顺手给**已有**测试目录上锁（**工作区配置 `脚本` 节指定的上锁 / 解锁脚本**，技能不携带；仓里没有 `__tests__/` 就不锁）。

**本地服务随分支走**：需求分支建完即由工作区 `dev` 指令托管启动（实现源 `指令/ops/svc.sh`，端口 = 需求id后4位，如 U-2998 → 2998；细则见 `create-requirement-branch/references/本地服务.md`）——「服务器地址 / 关服务」随时说一声即可（`dev` / `stop` / `del` / `list`），你也能 `pm2 ls` 自查。

**分支用完了要回收**——说「检查分支合入情况」进 `branch-merge-status`（**只读**）：逐条判定**已进生产 / 只进测试线 / 未合入 / 空壳分支**四类（空壳 = 从基线拉下来后一行没改，"未进生产 = 0"容易把空壳误当成已合入），顺带报双向分叉、worktree↔分支、pm2、开放 MR。说「清理 <需求号>」进 `cleanup-requirement-branch`：**只清已进生产且非空壳的分支**，范围含本地开发分支、本地 To-test、远程两者、pm2 服务与 worktree 目录；脚本默认 **dry-run**，先列清单、确认范围（默认问一句"含不含远程分支"）才真删，脏 worktree / 删不掉 / 远程报错一律停下问。

#### 6. 手动解决合并冲突（resolve-merge-conflict）

本地修改分支与远程/其他分支冲突时触发，例如：

- "解决冲突"、"处理合并冲突"、"同步远程有冲突"
- "pull 冲突了"、"别覆盖本地"

**必须** fetch 后比对差异，只在本地修改分支上手改文件。**禁止**主动 `merge`/`pull` 把对方（含测试分支）合入本地；**禁止** `reset --hard`、整树 `checkout` 对方分支、无脑 `--theirs` 等覆盖式解决。

#### 7. 开发中规范（development-guardrails）

改代码时的附加约束。**全局使用请配置 Cursor User Rules**（见上文），并要求改代码前 **Read 本 skill 全文**。

| 机制 | 作用 |
|---|---|
| **User Rules** | 强制「先 Read development-guardrails」 |
| **Skill description** | 匹配改代码/调试/修复等任务，提示必须 Read |
| **Skill 正文** | 改代码前硬约束（7 条 + Java 分支 5b）+ Part A 注释 + Part B 调试埋点 + Part D 交付取证 + Part E 长输出 + Part F 审查后处置 |

- **改代码前硬约束（7 条 + Java 分支 5b，任何时候生效）**：1-3 角色与测试边界（测试与实现分离 / 不为过测改测试 / 测试目录默认禁改）、4 平台边界、5 语言与文件类型（TS 仓新文件一律 `.ts`/`.tsx`）、**5b Java 语言分支（写 / 改 / 评审 Java 必读 `references/java-coding-standards/Java编码规范.md`，阿里 P3C 黄山版）**、6 身份守卫（多会话并行写共享面前核对需求 id）、7 分支纪律（只在 dev 分支写代码）
- **Part A 代码注释守卫**：任何代码修改
- **Part B 问题调试控制台埋点**：问题未完整解决或缺少运行时证据时，复现全程静默采集，完成后统一输出一份诊断报告
- **Part D 交付取证（改完不等于验完）**：合线后 / 置「已解决」前 / 被点名复验 / 当天收尾——先有一条别人能照着复现的现场结论（在哪 + 怎么操作 + 看到什么），本机用例全绿不算验过
- **Part E 向用户输出（长输出铁律，2026-11-24）**：不看场景——内容长、或属于用户要复制走的成品文案 → 写成文档并自动打开，对话里只留结论与路径（见上文「向用户交付」）
- **Part F 审查后处置（2026-11-24）**：已有审查结论要落地时，**不改运行时行为**的低风险项（补测试用例 / 注释用词 / 与代码不符的文档 / 无用导入与死代码 / 命名一致性 / lint 格式）直接改、不问；会改行为或公共契约的仍先报后问

#### 8. 代码审查与改后收尾（full-code-review）

说出以下任一关键词即可触发：

- **审查**："审查一下"、"全面审查"、"快速看一下"、"提交前检查"、"full review"——智能分级 L0–L3，**5 个维度标准内置**（通用 / 静默失败 / 类型契约 / **测试质量** / 影响面与回归）；通用代理另带**注释、简化**两份附加清单（不再单独占子代理）。**L3 派 5 个子代理**（重档把「测试质量」拆成覆盖 / 变异两个 → 6 个）
- **改后收尾**："影响面"、"回归测试"、"测什么"、"改动范围"——**用户提出或 agent 按第 0 步判定命中风险时才做**（不再默认附带；改完代码必须汇报是否按规范审查过）交付影响面清单与必测/建议测回归方法（GitNexus MCP 优先）；原 `change-impact-regression` 已并入本技能（2026-10-13）

与 guardrails **分工**：guardrails 管改中与调试；本技能影响面回归维管改后防间接漂移。

- **界面类报告载体（2026-12-09）**：审查报告与优化清单用 `ui-review-pipeline/references/审查报告与优化清单模板.html`；原型设计说明用 `ui-ux-redesign/references/原型设计说明报告模板.html`（只承载原型之外的信息，原型页用正文链接指向）。两者共用通用交互骨架（版本切换、默认最新、勾选评论、导出处理单、回写），但字段体例各自专属——UI 审查用「现象 / 影响 / 期望 / 视觉对照」，原型说明用方案字段，均不套代码审查字段；落 `paths.uiPrototype` 目录模板，文件名按 `layout.specFile` 规范，不写死路径。
- **报告载体（2026-12-08）**：L2 / L3 报告写进技能内置 `references/代码审查报告模板.html`，落点读工作区配置 `paths.codeReview`（目录模板 + `layout.specFile` 文件名规则，技能不写死）；新审查作为新版本插在最上面，默认选中最新；用户勾选 + 评论 → 导出处理单 → agent 回写同一份文件，不另存新文件、不建 index 入口。

#### 9. 测试用例编写（test-case-authoring）

用户说**编写 / 增加 / 优化 / 补充测试或测试用例**（含 E2E）时：

- **Part A 红灯验收**：编写用例时对当前代码**预期为红**；绿了返工用例；**写完不要自动修业务代码**  
- **Part B E2E 控制台**：`console` / `pageerror`、allowlist、`[E2E-DIAG]`、`[E2E-CONSOLE-REPORT]`  
- **Part C 测试驱动调试**：用 spec 查 bug 时 Agent **自跑测试**、按需加采集、读 `[TEST-DEBUG-REPORT]` 后再修产品（与 Part A 区分）

触发词示例：「写测试」「Playwright/E2E」「用测试查原因」「跑 spec 调试」「测试失败排查」

安装：

```powershell
Copy-Item -Recurse test-case-authoring $env:USERPROFILE\.agents\skills\test-case-authoring
Copy-Item -Recurse test-case-authoring $env:USERPROFILE\.cursor\skills\test-case-authoring
```

若曾安装独立 `e2e-console-monitoring`，可删除旧目录，统一使用本 skill。

可选 User Rules：

```text
编写/增加测试：Read test-case-authoring Part A+B。用测试/spec 查 bug：Read Part C，自跑测试并读 [TEST-DEBUG-REPORT] 再改代码。勿与「只写用例不修产品」混用。
```

#### 10. 类人视觉检查、测试或验收（human-like-testing）

用户说**类人视觉检查、测试或验收 / 像人一样测试 / 测一下 / 自测验收 / 修复后自己验证**时：

- **第 0 步读「测试环境卡」**：工作区 AGENTS.md/CLAUDE.md 类人测试章节 → `docs/testing/` → 没有就让 Agent 现场摸底生成并确认落卡（跨工作区通用件，七项：启动 / 地址 / **登录与凭据** / 页面形态 / 桥接 mock / 取证 / 沉淀）；**测试账号**读 `工作区配置.json` 的 `testAccounts`（懒初始化：缺哪条问用户要哪条，要到追加进数组、保持合法 JSON，下次直接用）；报告里不复述密码
- **类人三标准**：决策在线（每步看 snapshot 再动）、感官真实（读渲染结果不读代码）、路径与用户一致（走 UI 不绕过界面）
- **六步闭环**：验收判据先行 → 复现 → 取证三件套（console+network+DOM）→ 分层定位 → 最小修复 → 再验证（含边界），≤5 轮超限人工介入
- **防作弊**：禁止放宽断言换绿；数据归属一律 DOM 断言非截图；交付必附 diff + 证据链报告

触发词示例：「类人视觉检查」「类人测试」「类人验收」「像人一样测」「测一下这个页面」「自测验收」「修复后自己验证」

安装：

```powershell
Copy-Item -Recurse human-like-testing $env:USERPROFILE\.agents\skills\human-like-testing
Copy-Item -Recurse human-like-testing $env:USERPROFILE\.cursor\skills\human-like-testing
```

与 `test-case-authoring` 分工：写用例 / 红灯 / 测试驱动调试走后者；像人一样操作页面自测验收走本 skill。

#### 10.5 视觉路径记忆（visual-route-memory）

**凡是靠看画面 / 截图判断结果的任务都用得上**，载体不限浏览器：网页、桌面应用、设计稿与原型、报表图表、模拟器、命令行产图都算。

- **第一次动手调画面前必读**：只读工作区 `Docs/视觉路径卡/索引.md` 与命中的那一个画面文件，复用进入状态 + 走最短入口 + 按模块步骤调出画面 + 按取证设置截图
- **细分到画面 → 模块 → 步骤**：哪个模块怎么进、按钮在哪、点什么、等什么，一行一步；只记上次花了探索成本的非显然步骤
- **不会撑爆上下文**：索引 ≤50 行、单文件 ≤120 行，一次任务只读索引 + 1 个文件（≈6–7K tokens），其余卡片不进上下文
- **agent 自动跑测试也会生效**：不靠用户措辞，靠被测项目根 `AGENTS.md` / `CLAUDE.md` 或工具 User Rules 里的一条常驻规则（可直接粘贴的片段在技能正文）；只靠技能列表**不保证**被读到
- **只记手法，不记结果**：通过 / 不通过、测出什么问题、数据值、期望值、截图内容、失败结论、修复建议一律不写进卡；测试报告另放别处
- **核对就位判据**（载体特征 + 结构信号），对不上判手法失效、降级重走并追加失效记录（只写手法变更）
- **只在四种情况写回**：首次摸出手法 / 发现更短路径 / 旧手法失效走通了 / 进入方式变了；命中成功只改「最后验证」
- 卡里不写明文密码、token 值、测试数据值，只写「从哪取」；历史条目与失效记录不删
- 落点是**目录**，可被 `工作区配置.json` 的 `paths.visualRoutes` 覆盖；失效条目移进 `归档/`，建议整个目录不进 git

触发词示例：「打开 XX 页面」「把 XX 画面调出来」「截个图看看」「报表出图」「别再一步步点了」「上次怎么进来的」

与 `类人视觉检查、测试或验收` 分工：本技能管**画面出来之前**（含截图设置），`类人视觉检查、测试或验收` 管**画面出来之后**的判定与报告。
与 `知识沉淀` 分工：**手法**进工作区路径卡，**结论 / 判断 / 业务知识**进全局 `~/kb/`；两边不互相写。

#### 11. 日报编写（共享日报 · 2026-09-22 口径）

三个技能各管一段，按 **共写 → 收口** 配合：

| 技能 | 管什么 | 触发示例 | 落盘 |
|:---|:---|:---|:---|
| `report-pipeline` | 采集与共写：阶段完成即更新共享日报里自己会话的块 | 「记一下」「总结工作」「整理今天的工作」 | `<工作区根>/工作汇报/YYYY-MM-DD/【需求id_需求标题】.md` |
| `report-draft-filter` | 分拣：口语化小结去噪、归类成日报条目 | 「这些哪些该写」「把这段小结整理成日报」 | 同一份文件 |
| `report-writer` | 收口：补今日总览、核对必填、红线自检（内附规范原文） | 「出日报」「检查这份汇报合不合规」 | 同一份文件（不另立成稿） |

**核心规则（2026-09-22 用户口径）**：

- 每个工作区每天一个**日期文件夹**：`工作汇报/YYYY-MM-DD/`，按需求一份 `【需求id_需求标题】.md`；不建素材卡、不另存成稿；同需求多 agent 共写同一份文档，不需要考虑冲突的问题；只写当天文件夹、不改历史日期的文档。
- **以工作分支为维度**：一个分支一节；同一分支的多个会话**共同维护该分支的「工作总结」**——A 开发登录模块、D 在 A 基础上继续，两人共写登录模块节；B 修 bug、C 加强密码校验，各自维护自己的节。
- **只更新自己的会话记录**：不重排、不删改他人内容；写入前先重读最新文件，只做局部修改。
- **每个工作节点带时间**：工作总结、会话记录、卡点 / 异常 / 明日 / 复盘的每条都带 `[HH:MM]` 时间要素——A、D 共写同一份总结时按时间排序、归属清楚，不会写乱。
- 内容质量仍按 v3 规范：TAPD ID 不许编、四要素、执行差异、协同人、卡点 6 项、敷衍话术禁令；提交时限次日 09:30 前。
- 需要正式 v3 五栏提交文本（评分器解析用）时，由 `report-writer` 从共享日报一次性生成并直接交付，不在工作区另存第二份。

**日常怎么用（两拍）**：

```text
① 做完一件事  → 说「记一下」，或直接把工作小结 / 语音转写稿丢过来
     → 更新共享日报里自己会话的块（分支小节：会话记录 + 工作总结相关句）

② 当天收工前  → 说「出日报」
     → report-writer 在共享日报上收口：补今日总览、核对必填、跑红线自检
```

- 不用刻意说「记一下」——发一段工作小结、贴个语音转写稿，技能都会按采集规则处理。
- 精确数字（测试数、耗时、前后对比）当天不记就容易失真，这是两拍节奏存在的唯一理由。
- 周报按需：落 `Reports/weekly/`；采集时额外记计划/实际完成日与方案链接版本号。
- 所有文件都在**工作区**里，不在技能目录下；落点在 git 仓库时，自行决定是否把 `Reports/` 加进 `.gitignore`。
- 项目名不写死，取自当天素材；唯一写死的是报告作者本人姓名（何成标）。

#### 12. 知识沉淀（knowledge-precipitation）

说出以下任一关键词即可触发：

- "沉淀一下"、"沉淀知识"、"记进知识库"、"更新业务文档"

把开发与对话中值得长期记住的知识，沉淀进**全局知识库** `~/kb/<slug>/`（每库独立 git + wiki 结构，支持查重、lint 与企业同步）。**业务结论是第一公民**：按意图路由到 6 个子 skill（初始化 KB / 收录来源 / 捕获结论 / 更新关联页 / 检索 / lint），**总结工作内容时自动落盘，不等确认、不提问**（交互触发仍走主动提议 + 一句确认）；也被 日报采集共写 / 日报撰写 / 代码审查（影响面与回归）/ 改动记录 / 方案（锁定阶段）/ 生成提交 在收尾时挂载调用。只沉淀，不改业务源码。

#### 13. 工作区配置（workspace-config）

用户说**「配置工作区」「工作区配置在哪」**，或**任何技能第一次在本工作区干活**时：

- **一句话**：技能只写"怎么做"，工作区特有的"在哪、是谁、叫什么"全部放配置里
- **配置位置**：`<工作区根>/工作区配置/工作区配置.md`（+ 资源目录 `Docs/工作区配置/`），**不进 git**
- **字段八节**：仓库与端 / 服务与端口 / 落盘路径 / 人员与角色 / 外部系统 / 测试 / 规范源 / 脚本
- **懒初始化**：开工前先读配置 → 缺哪项**只问那一项** → 要到**写回配置** → 当次就用、下次不再问
- **这就是技能能通用的原因**：换工作区 / 换公司时技能一个字不用改，只备一份配置

### 文档输出位置

所有方案文档统一写入项目根目录的 `Plans/` 文件夹，结构如下：

```
Plans/
├── 归档/                               # 已锁定主题（只读）
│   └── 2026-06-01-P2P传输/
│       ├── 01-架构设计.md
│       ├── execution-plan.md
│       ├── COMPLETED.md
│       └── UNEXECUTED.md
├── 未完成池/                           # 锁定主题时写入精简摘要
│   └── 2026-06-09-剪贴板同步.md
├── 2026-06-09-剪贴板同步/              # 进行中主题
│   ├── 01-跨平台选型.md                 # 第 1 轮讨论
│   ├── 02-性能策略.md                   # 第 2 轮讨论
│   ├── execution-plan.md                # 待执行方案（三技能固定文件名）
│   ├── COMPLETED.md                     # 执行结果确认
│   └── UNEXECUTED.md                    # 未执行/遗留事项
└── 2026-06-09-登录安全随手记.md         # 独立讨论文件
```

主题文件夹、各轮讨论、独立笔记、`Plans/未完成池/` 摘要名等 **优先中文**；`Plans/` 下固定子目录为 **`归档/`、`未完成池/`**，主题内附件目录为 **`附件/`**；`execution-plan.md` / `COMPLETED.md` / `UNEXECUTED.md` 为三技能固定清单文件名。细则见 `plan` skill §命名与语言规范（本技能 `SKILL.md` 与 `references/` 三阶段细则共用）。遗留 `Plans/_backlog/`、`assets/` 只读兼容。

## 核心设计原则

### 锁定机制

- **唯一入口**：只有 `plan`（锁定阶段）可以将主题移入 `Plans/归档/`，其他技能均不得越权
- **明确授权**：只有用户明确表达“锁定主题”或同等直接锁定意图时，才允许进入锁定流程
- **锁定前校验**：必须先核对 `execution-plan.md`、`COMPLETED.md`、`UNEXECUTED.md` 是否形成闭环，发现遗漏不得锁定
- **未完成归档**：锁定后将 `UNEXECUTED.md` 精简写入 `Plans/未完成池/`
- **权限判断**：主题位于 `Plans/归档/` 下即已锁定（不再使用 `STATUS.md` 或 `[LOCKED]` 前缀）
- **不可修改**：归档后文件夹内所有文件不可再编辑

### 未完成池（Plans/未完成池/）

- `Plans/未完成池/` 是专用文件夹，**不是普通主题**，不参与主题扫描与延续判断（遗留 `Plans/_backlog/` 同等排除）
- 每个主题执行后，未完成事项记录在主题内 `UNEXECUTED.md`
- 锁定主题时，`plan`（锁定阶段）将其精简整合，写入 `Plans/未完成池/{与主题文件夹同名的中文名}.md`
- **不做链式继承**：新主题不会自动复制上一主题的遗留清单
- 如需参考历史遗留，用户主动查阅 `Plans/未完成池/`，自行决定是否纳入新方案

### 方案讨论模式 ≠ Claude Code Plan Mode

| | 方案讨论模式（`plan` 技能讨论阶段） | Claude Code 内置 Plan Mode |
|---|---|---|
| 编辑文件 | ✅ 可读写 | ❌ 限制 Write/Edit |
| 编辑范围 | **仅限 `Plans/` 目录** | 无法编辑任何文件 |
| 编辑实际代码 | ❌ 禁止 | ❌ 禁止 |
| 目的 | 记录讨论、生成方案文档 | 设计实现方案 |

## 常见问题

**Q: 如果我已有 `Plans/` 目录，安装后会冲突吗？**

不会。技能完全遵循 `Plans/` 目录下的文件组织规则，与已有文件共存。

**Q: 能否跳过讨论阶段直接执行？**

可以。如果你已经手动创建了 `execution-plan.md`，直接说"开始执行"即可触发执行流程。

**Q: 锁定后还能修改吗？**

不能。锁定后该主题文件夹内的所有文件不可再修改。如需延续，请说"讨论方案"创建新主题；历史遗留可查阅 `Plans/未完成池/`。

## 作者

- GitHub: [@planarcat](https://github.com/planarcat)

## 许可

本项目为零依赖的 Claude Code 技能规范，可自由使用和修改。
