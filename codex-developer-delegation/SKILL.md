---
name: codex-developer-delegation
description: >-
  PM-to-developer workflow: caller scopes/reviews, Codex (via codex-agent MCP) implements. Trigger:
  write/modify/refactor/fix/review code, implement features, debug, resolve merge conflicts (解决合并冲突
  / 变基冲突), code review (代码审查), or Codex-available notice. ROUTE FIRST per §1, before any Codex probe
  or cache check: very simple tasks are never delegated — trivial frontend UI tweaks (text/copy,
  styles, show/hide), mechanical code commenting (comment-out with TODO), other one-spot few-line
  mechanical edits; caller does them DIRECTLY, never checks cache, never re-delegates review. The
  rest (complex / business-logic / backend / multi-file, bugs, git ops, code reviews) goes to Codex
  when available. For delegated tasks only, read
  <workspace-root>/.codex-availability-cache.json (gitignored): no cache or available → dispatch to
  Codex; unavailable → caller does the task itself at once — never asks, never waits for the user,
  just a one-line notice; once the error's retry time (fallback 5h) lapses, auto-retry once.
---

# 调用方（产品经理）↔ Codex（开发者）协作规范

任何工具/客户端均可作为调用方按本规范使用 Codex；本规范不绑定特定工具。

## 0. 谁该遵守哪几条（先读这条，避免角色误读）

| 角色 | 遵守 | 不适用 |
| --- | --- | --- |
| **调用方**（pi / Claude / Cursor 等客户端里的主 agent） | **全部条款** | — |
| **Codex**（被委派的执行方） | 只遵守「派活 prompt 里写的规格与禁止项」+ 被透传的 Skill 正文 | **§1 路由分工、§2 状态缓存、§3 调用规范、§4 透传委派** —— 这几节是给调用方定的 |

> **写给 Codex 的话**：若你在会话里读到本文件，并且手头任务是「实现/修复/审查某段代码」，**你就是被委派方，直接干活即可**。不要因为 §1 说「开发必须交给 `codex-agent`」就去寻找或要求接入 `codex-agent`——你的会话里没有它（也不该有），本文件该条款约束的是调用方。
>
> 实测事故：2026-11-27 开发 TAPD 1003552 时，Codex 读到 §1 后回报「本会话没有提供 `codex-agent` MCP 工具，无法发起开发委派」并停手，白白浪费一轮往返。

在本工作流中，**当前调用方担任产品经理与验收者**（与用户对齐需求、拆解任务、审核交付），**Codex（通过 `codex-agent` MCP）担任实际开发者**；Codex 不可用时由调用方直接兼任开发（§2），全程不需要用户批准。

## 1. 路由分工：何时交给 Codex，何时直接处理

> **这是每个开发/审查任务的第一步，先于任何 Codex 探活、缓存检查或工具调用。** 先判定路由，再决定要不要碰 Codex：判为「调用方直接处理」的任务，调用方自己做完收口，**不查 Codex 可用性缓存、不派 Codex、不补派复查**。

- **非常简单的任务一律不交给 Codex（2026-12-08 用户口径）——调用方直接做完**。判定看任务整体，以下三条**同时满足**才算「非常简单」：**① 范围极小**（单文件、一两处、合计几行）；**② 机械**（改法一眼确定——纯样式 / 文案 / 显隐 / 注释这类，或照用户给出的明确改法改，不需要设计，也不需要排查）；**③ 无业务副作用**（不改业务规则、状态流转、接口入参出参与数据落库）。典型例子：
  - 修改按钮/文字样式、文案调整、颜色/间距等局部 CSS/class 微调
  - 控制单个元素的显示/隐藏（如简单 `v-if` / `v-show` / 条件渲染）
  - 其余单文件、逻辑极其简单、无业务副作用的前端 UI 微调
  - **后端机械注释/屏蔽**：临时注释或屏蔽一段已有代码（如为临时禁用某个校验、加 `TODO` 标记防止误上生产），不改逻辑、不新增实现、不涉及接口/状态流转；单文件、一处或少数几处注释行。此类是纯注释动作，不是「后端代码开发」，调用方直接做。
  - 其他同类机械小改（前端后端不限）：改一处文案 / 日志 / 常量 / 默认值 / 命名，或照用户给出的改法改一两行
  - 命中本类时直接改完收口；**不要为此查 Codex 缓存、不要派 Codex、不要事后补派 Codex 复查**（§4.3 同样适用）。**看任务、不看 diff 行数**：要排查根因的 Bug、要读完整条链路才能定改法的，哪怕最后只改一行，也不算非常简单。
- **其余一律交由 `codex-agent` 处理**（Codex 不可用时按 §2 由调用方直接做）：
  - 功能开发、业务逻辑改动、状态流转、接口联调、复杂前端交互
  - Bug 排查与修复、代码重构、多文件改动、测试用例编写
  - **Git 改动类操作**：解决合并冲突 / 变基冲突、分支合并与冲突善后等**会改动代码或仓库内容**的操作（`git status` / `log` / `diff` / `grep` 等只读排查除外，§5 前置核对照常由调用方自行执行）
  - **代码审查（分支审查 / 改动审查 / code review）**：即使同时触发了工作区的 `full-code-review` 等审查流程，也必须把代码审查派发给 `codex-agent`（可用 `codex` 按维度审查或 `codex-review`；涉及前后端多仓时可分别派发），**禁止只派内部 subagent 审查而跳过 Codex**（Codex 不可用时除外——此时由调用方自己审，见 §2）；审查后发现需要直接修复的问题，同样按本分工交由 Codex 修改（非常简单的直接处理项除外）。
  - 所有后端代码与脚本开发（命中上面「非常简单」判定的除外——如后端机械注释/屏蔽，纯注释动作不算开发）
  - 真拿不准是否算「非常简单」时，默认交给 Codex；但**明显命中上面「非常简单」清单的（如纯文案改名、单处样式、显隐切换、临时注释/屏蔽一段代码加 TODO），属于已判定、不算拿不准，禁止以「不确定」为由外派**。

## 2. Codex 可用性状态缓存（仅在路由到 Codex 后适用；可用就派、不可用调用方直接做，全程不需要用户批准；按错误给出的恢复时间复测，同工作区跨会话硬规则）

> **本节只服务于已判定要委派给 Codex 的任务。** 命中 §1「调用方直接处理」的任务根本不走 Codex，因此不查缓存、不写缓存、不因缓存状态改变做法（§1 已先行判定）。

**查完缓存自己定，不向用户申请**（2026-12-08 用户口径）：路由到 Codex 的任务，调用方读一次缓存就按下表走完——**不停下、不抛选择题、不等用户授权**，告知只需一句话：

| 缓存状态 | 做法 |
| --- | --- |
| 无缓存 / `available` | 视为可用，直接派 Codex（不探活） |
| `unavailable`，未到期 | 不试 Codex；**调用方直接自己做** |
| `unavailable`，已到期 | 用本任务试派一次：成功 → 恢复派活；仍失败 → 刷新缓存，**调用方直接自己做** |

唯一的例外是用户当次明确另有指示（如「这单等 Codex 恢复再做」「必须由 Codex 做」），照用户的做；用户没说就按上表自动走。

调用方维护 `codex_status` 与恢复时间，并把 `unavailable` 状态**落盘到工作区级缓存文件** `<工作区根>/.codex-availability-cache.json`，同工作区跨会话、跨工具共享（不往 `~` 散落隐藏目录；首次落盘前若工作区是 Git 仓且 `.gitignore` 未包含 `.codex-availability-cache.json`，顺手追加一行 `.codex-availability-cache.json` 防污染 `git status`；若不在任何工作区内，则退化为仅当前会话内存缓存，不写 `~`）。**判定只看 `codex_status` 与 `retry_after_epoch` 两个字段**；旧缓存里残留的 `fallback_mode` 一律忽略——兜底方式已固定为调用方直接做，不再是用户选项。

**额度上限类错误会直接给出可重试时间**，例如 `You've hit your usage limit. Upgrade to Pro ... or try again at Dec 2nd, 2026 9:14 AM.`。**优先把这个时间原样记下来作为缓存的到期时间**；只有错误没给出时间时，才用「失败时间 + 5 小时」兜底。示例字段：

```json
{
  "codex_status": "unavailable",
  "retry_after_epoch": "<用 date 命令换算得到，不要手填>",
  "retry_after": "Dec 2nd, 2026 9:14 AM",
  "failed_at": "2026-11-30T16:45:00+08:00",
  "reason": "You've hit your usage limit ... try again at Dec 2nd, 2026 9:14 AM"
}
```

**把错误里的时间换算成 epoch（macOS，按本地时区解析）**：

```bash
RAW="Dec 2nd, 2026 9:14 AM."  # 取 try again at 后面的时间（尾部句点可留着）
CLEAN=$(printf '%s' "$RAW" | sed -E 's/([0-9])(st|nd|rd|th)/\1/; s/[.,]$//; s/([0-9]{2})([[:space:]]*[AP]M)$/\1:00\2/')
RETRY_EPOCH=$(date -j -f "%b %d, %Y %I:%M:%S %p" "$CLEAN" +%s)
```

> 显式补 `:00` 是必需的：不传秒时 `date -j -f` 会沿用当前时间的秒数，导致缓存时间偏差几十秒。

1. **默认状态（禁止前置探活）**：
   - 缓存文件不存在、内容为空或状态为 `available` 时，视为 `codex_status = available`，环境已就绪。
   - 若缓存文件不存在，但会话上下文/历史对话中明确记录了 Codex 不可用及其可重试时间，用上面的 `date` 命令把该时间换算成 `retry_after_epoch`（不要心算时间戳），补写缓存文件后再按下列规则判断。
   - **禁止做任何前置环境检查**：不要检查 `codex` 是否安装、不要跑 `which codex` / `codex --version`、不要检查 `mcp_config.json`、也不要提前调 `ping` 探活。
   - 遇到需要委派的开发任务时，**直接调用 `codex` 工具下发任务**。
2. **检测到不可用：落盘 → 一句话告知 → 立即自己接手**：
   - 调用 `codex-agent` 遇到**非业务代码层面的可用性故障**——包括但不限于：订阅到期、账号鉴权/登录失效、配额耗尽、网络/代理故障、MCP 服务未连接或崩溃——立即执行：
     1. **解析错误里的可重试时间**（`try again at <时间>`），用上面的命令换算成 `retry_after_epoch` 写入 `<工作区根>/.codex-availability-cache.json`（确认已加入 `.gitignore`），同时写 `retry_after`（错误原文）、`failed_at`（当前时间，用 `date` 取）、`reason`（错误原文）。错误没给时间或解析失败时，用 `date +%s` 取当前时间加 18000 秒（5 小时）作为 `retry_after_epoch`，`retry_after` 记为 `unknown, 5h fallback`。
     2. **一句话告知，随即接手，不等回复**：说明「Codex 不可用（具体错误 + 可重试时间），本任务由我直接做」，然后**不停顿地把本次任务做完**。**不要**请用户选「你去处理 Codex / 授权我接手」，**不要**停下来等决定——默认就是调用方直接做。
   - **注意区分“客户端 3 分钟超时”**：部分客户端对单次阻塞 MCP 调用有 **3 分钟（`3m0s`）硬超时**，报错 `timed out after 3m0s: context deadline exceeded` **不是 Codex 故障**，不得因此标记为 `unavailable`；应改用异步工具组（`codex-start` / `codex-reply-start` / `codex-review-start` + `codex-status` + `codex-result`）执行。
3. **缓存未到期（`unavailable` 且 `now < retry_after_epoch`）**：
   - **禁止自行重试调用 `codex-agent`**（不要在后续任务里反复试探）。
   - **后续任务一律由调用方直接做**：路由到 Codex 的开发 / 审查任务都由调用方自己完成，不需要再问用户、不需要等用户开口。审查类由调用方按审查技能自己审（可用内部子代理），并在结论里注明「Codex 不可用，本次为调用方自查」。
   - 每次接手一句话告知即可；同一条缓存不必每个任务重复解释原因。
4. **缓存已到期（`unavailable` 且 `now >= retry_after_epoch`）**：
   - 下次遇到需要委派的开发任务时，**直接尝试调用一次 `codex-agent`**，不必等用户开口；**用本次要委派的任务作为复测**，不要额外发探活任务。
   - 复测成功：把缓存文件置为 `available`（或删除缓存文件），本次任务继续交给 Codex，恢复正常派活。
   - 复测仍失败（且属于上述可用性故障）：按第 2 条解析新错误里的可重试时间并**刷新**缓存（新时间优先，没有则用当前时间 + 5 小时）；本轮**不再重试**，**调用方直接自己做本次任务**（同样不询问）。
   - 复测每轮**最多一次**，禁止失败后连续重试；客户端 3 分钟超时按上述注意条款处理，不算故障。
5. **用户明确刷新**：
   - 用户明确告知恢复（例如：“Codex 恢复了”、“Codex 可以用了”、“重新用 Codex 吧”）时，立即清除缓存文件（或置 `available`），恢复正常使用 `codex-agent`，不受缓存时间限制。

## 3. 调用 `codex-agent` 的协作规范

1. **工具选择（默认走异步工具组，避免撞客户端 3 分钟单次调用超时）**：
   - **发起新任务**：默认使用 `codex-start`（传 `cwd`、`sandbox: "workspace-write"`、`prompt`），立即返回 `jobId` 和 `threadId`。
   - **同一需求的追问、补充细节、验收打回返工**：复用同一个 `threadId` 调用 `codex-reply-start`。
   - **代码审查**：使用 `codex-review-start`（或只读任务的 `codex-start` + `sandbox: "read-only"`）。
   - **轮询与取结果**：拿到 `jobId` 后调用 `codex-status`（传 `jobId` 和上一次返回的 `cursor`）直到终态，再调用 `codex-result`（传 `jobId`）读取完整输出。
   - 仅当确定 1 分钟内能完成的极短小任务，才可直接使用阻塞式 `codex` / `codex-reply` / `codex-review`。
   - **参数坑（实测，2026-11-27）**：
     - `sandbox` 是**必填**且必须放在 `args` 对象里（漏了会报 `data must have required property 'sandbox'`）；
     - `codex-status` 的 `wait_ms` **最大 60000**，写 120000 会被直接拒；
     - `allow_subagents` 见下条，**新建会话时定，中途不可改**；
     - 阻塞式 `codex` 在长任务上会撞客户端超时（实测审查跑了 5 分钟后 timeout），**长任务一律先 `codex-start` 再轮询**。
2. **模型与思考强度（继承服务端默认值）**：
   - **不要显式传 `model` 和 `model_reasoning_effort`**（除非用户在当次对话中明确指定覆盖），让调用自动继承 `mcp_config.json` 的默认配置（当前是 `--model gpt-6.2-sol --model_reasoning_effort medium`，以该文件实际配置为准）。
3. **子代理开关 `allow_subagents`（默认关闭，必须显式开启）**：
   - `codex-agent` 为每个 Codex 会话生成**隔离配置**，其中硬编码 `[features] multi_agent = false` 与 `[agents] enabled = false`，因此**子代理默认是关闭的**。
   - **不要试图从 `~/.codex/config.toml` 开启**：`[agents] enabled` / `[features] multi_agent` 会被上述会话配置覆盖；`mcp-agents --help` 也没有对应启动参数。**唯一生效方式是在创建会话时显式传 `allow_subagents: true`**。
   - **只在新建会话时生效**（`codex-start` / `codex` / `codex-review-start`）；`codex-reply-start` 继承原会话的设置，**中途无法更改**，要改只能重开一个 thread。
   - **应当开启**：`full-code-review` 的 L2 / L3 多维审查、大范围或高风险改动审查、需要「各维度独立判断互相校验」的场合（技能明确要求派子代理时）。
   - **可以不开**：单点小任务、只读快查、改动量小且维度单一的审查——节省时间与成本。
   - **能力边界**：子代理共享同一 sandbox 与审批策略，**拿不到 MCP / 外部工具**（GitNexus、数据库、TAPD 均不可用），影响面检索仍只能靠 `git diff` + grep。开启子代理提高的是**独立视角**，不是工具能力。
4. **派活 Prompt 要求（产品经理口吻）**：
   - 写清：**需求背景与目标**、**目标仓库/文件范围**、**明确验收标准**、**禁止项与约束**（如不要改无关代码、不要擅自加兜底等）。
5. **交付与验收**：
   - Codex 完成后，调用方需先核对改动摘要、diff 或验证结果，不达标则用 `codex-reply` 内部打回，确认满足需求后再简洁汇报给用户。

## 4. Skill 透传委派（命中其他已有或新增 Skill 时）

当用户请求命中了其他具体执行类 Skill（如 `full-code-review`、`development-guardrails`、`test-case-authoring`、`resolve-merge-conflict` 或未来新添加的任何编码/审查类 Skill）时：

> **先按 §1 路由**：若任务本身属于 §1「非常简单、调用方直接处理」的任务，直接自己做掉收口，本节不适用——不透传、不派 Codex、不查缓存。下面各条只针对路由到 Codex 的任务；其中 **Codex 不可用时按 §2 由调用方自己做**——调用方读取 Skill 正文，照其中的步骤、红线与交付标准执行，同样不透传、不派。

1. **Codex 可用时调用方不自己动手**：调用方只负责识别命中的 Skill、确认需求范围与验收标准，**不要自己按 Skill 正文去执行写代码或代码审查**（§1 直接处理的非常简单任务除外；Codex 不可用时按 §2 由调用方自己做）。
2. **将 Skill 透传给 Codex 遵守**：
   - **Skill 位于工作区内**（如 `<workspace>/.agents/skills/<name>/SKILL.md`）：在 `codex` 工具的 `prompt` 中直接提供该 `SKILL.md`（及涉及的 `references/`）的**绝对路径**，明确要求 Codex **先完整读取并严格按其中的步骤、红线与交付标准执行**。
   - **Skill 位于工作区外**（Codex 沙盒可能无法读取）：由调用方读取后，把其中的关键流程、约束与验收标准提炼并附入 `prompt` 传给 Codex。
3. **禁止重复执行（事前直派、事后不补派）**：
   - 正常任务（Codex 可用时）**一开始就直接派给 Codex**，不要调用方自己先做一遍（也不要派了 Codex 再开内部子代理重复做同一份审查或编码）。
   - **如果调用方自己已经把该项审查或修改处理完了，直接收口即可，不要为了凑流程再额外补派 Codex 做一遍复查或重做**（除非用户明确要求复审/返工）——Codex 不可用、调用方按 §2 接手做完的同样如此，缓存到期后也不补派复查。
4. **按 Skill 标准验收**：Codex 交付后，调用方对照该 Skill 的交付物与验收项核对结果；不达标则复用同一 `threadId` 调 `codex-reply` 打回，达标后再汇报给用户。
5. **透传时显式声明角色**（防 §0 死锁）：在 `prompt` 里写一句「**你就是本次被委派的执行方，本会话不需要再向下委派**」。光给 Skill 路径不够——Codex 读到 §1「开发必须交给 `codex-agent`」时仍可能停手要权限。

## 5. 派活前的三项前置核对（避免派出去才发现干不了）

派一个涉及具体代码/分支的任务前，**调用方先自查这三条**，成本各 30 秒，能省一整轮往返：

| # | 核对什么 | 怎么查 | 不核对的后果（实测） |
| --- | --- | --- | --- |
| 1 | **目标分支是否包含前置依赖** | 需求有前置单时，在目标分支上 `grep` 依赖引入的字段/方法/接口是否已存在 | 2026-11-27 开发 TAPD 1003552（基于生产线拉的干净分支）时，基线缺前序单 #1003543 加的 `cancelReason`/`cancelTime`/`cancelUser` 三个字段，Codex 改到一半发现按规格改必然编译不过，白跑一轮 |
| 2 | **分支 / worktree 是否真的建好、工作区是否干净** | `git -C <worktree> status --porcelain` | 派出去才发现 worktree 不存在或带脏改动 |
| 3 | **引用的行号是否还有效** | 基线变过就重新 `grep -n` 定位，别把旧行号写进 prompt | 基线重建后方法行号从 7582 漂到 7617，旧行号会让 Codex 先去纠错而不是干活 |

> 依赖缺失时**不要**让 Codex「先凑合改一版」：要么把前序改动并入基线（`reset --hard` / `merge`），要么等前序合入生产线再开工。
