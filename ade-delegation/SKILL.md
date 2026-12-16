---
name: ade-delegation
description: >-
  PM-to-developer workflow driven by workspace config: caller scopes/reviews, an ADE coding agent (Codex / pi / others) implements. Use for write/modify/refactor/fix/review code, implement features, debug, 解决合并冲突, 变基冲突, 代码审查, 编码委派, coding-agent availability. Route per §1 before any probe: trivial edits caller does directly; everything else delegates per `ade.scenarios.*`, scenarios are ordered arrays of tool names resolving to an `ade.tools` pool (id/mcp/model/reasoningEffort; `mcp` is a hint only, not a hard channel) — agent discovers channels live (MCP/CLI/nested) and decides which to use by itself, max 2 hops; `"self"` = caller takes over. Full routing in §1–§4; config schema in references/工作区配置手册.md.
---

# 调用方（产品经理）↔ ADE 执行工具（开发者）协作规范

任何工具/客户端均可作为调用方按本规范使用**配置的 ADE 工具**；本规范不绑定特定编码代理。

**要驱动什么从工作区配置 `ade` 读，怎么驱动由 agent 现场判断，都不在本技能里写死。** **主写法**：先集中定义 `ade.tools` 工具池（对象，key = 工具名，value = `{id, mcp, model, reasoningEffort, options}`），三个场景 `ade.scenarios.<场景>` 各填**工具名有序数组**（末尾可写 `"self"` 兜底）；agent 按名字查池取配置，权限按场景自动定（develop=write，codeReview/uiReview=readonly）。**池里的 `mcp` 只作通道优先提示、不作硬约束**——通道由 agent 按当前会话实际能调到的能力发现并自己判断用哪个：直连 MCP、CLI、经另一个工具嵌套委派都算，**不预设通道优先级**，链深上限 2 跳防环。兼容形态：`{provider, model, reasoningEffort}` 能力声明项、场景内嵌完整对象项也可混用，无需迁移。配置写法见 `references/工作区配置手册.md`；缺 `ade` 键按工作区配置铁律带建议问一次、写回再用。

## 0. 谁该遵守哪几条（先读这条，避免角色误读）

| 角色 | 遵守 | 不适用 |
| --- | --- | --- |
| **调用方**（Claude / Cursor / pi / WorkBuddy 等客户端里的主 agent） | **全部条款** | — |
| **被委派的执行方**（Codex / pi / 其它 ADE 工具） | 只遵守「派活 prompt 里写的规格与禁止项」+ 被透传的 Skill 正文 | **§1 路由分工、§2 工具选择与缓存、§3 调用规范、§4 透传委派** —— 这几节是给调用方定的 |

> **写给被委派方的话**：若你在会话里读到本文件，并且手头任务是「实现/修复/审查某段代码」，**你就是被委派方，直接干活即可**。不要因为 §1 说「开发必须交给 ADE 工具」就去寻找或要求接入某个委派工具——你的会话里没有它（也不该有），本文件该条款约束的是调用方。
>
> 实测事故：2026-11-27 开发 TAPD 1003552 时，Codex 读到旧版 §1 后回报「本会话没有提供 `codex-agent` MCP 工具，无法发起开发委派」并停手，白白浪费一轮往返。

在本工作流中，**当前调用方担任产品经理与验收者**（与用户对齐需求、拆解任务、审核交付），**按配置选中的工具、由 agent 现场选中的通道驱动对应引擎担任实际开发者**；某通道不可用时换下一通道、某工具不可达时换下一项（§2）；**默认 `ask`——数组里没写 `"self"`、配置也没显式给备用路径时，所有工具都不可达必须停下问用户，禁止自己接手实现**（配置路线不可达铁律，见 `工作区配置`）。

## 1. 路由分工：何时委派，何时直接处理

> **这是每个开发/审查任务的第一步，先于任何工具探活、缓存检查或工具调用。** 先判定路由，再决定要不要碰 ADE 工具：判为「调用方直接处理」的任务，调用方自己做完收口，**不读 `ade` 配置、不查缓存、不派工具、不补派复查**。

- **非常简单的任务一律不委派（2026-12-08 用户口径）——调用方直接做完**。判定看任务整体，以下三条**同时满足**才算「非常简单」：**① 范围极小**（单文件、一两处、合计几行）；**② 机械**（改法一眼确定——纯样式 / 文案 / 显隐 / 注释这类，或照用户给出的明确改法改，不需要设计，也不需要排查）；**③ 无业务副作用**（不改业务规则、状态流转、接口入参出参与数据落库）。典型例子：
  - 修改按钮/文字样式、文案调整、颜色/间距等局部 CSS/class 微调
  - 控制单个元素的显示/隐藏（如简单 `v-if` / `v-show` / 条件渲染）
  - 其余单文件、逻辑极其简单、无业务副作用的前端 UI 微调
  - **后端机械注释/屏蔽**：临时注释或屏蔽一段已有代码（如为临时禁用某个校验、加 `TODO` 标记防止误上生产），不改逻辑、不新增实现、不涉及接口/状态流转；单文件、一处或少数几处注释行。此类是纯注释动作，不是「后端代码开发」，调用方直接做。
  - 其他同类机械小改（前端后端不限）：改一处文案 / 日志 / 常量 / 默认值 / 命名，或照用户给出的改法改一两行
  - 命中本类时直接改完收口；**不要为此查缓存、不要派工具、不要事后补派复查**（§4.3 同样适用）。**看任务、不看 diff 行数**：要排查根因的 Bug、要读完整条链路才能定改法的，哪怕最后只改一行，也不算非常简单。
- **其余一律委派给场景数组按顺序选中的工具**（按工具名查 `ade.tools` 池取配置，现场发现通道驱动；不可用时按 §2 换通道 / 换下一项 / 走到 `self` 接手 / 无 `self` 停问）：
  - 功能开发、业务逻辑改动、状态流转、接口联调、复杂前端交互
  - Bug 排查与修复、代码重构、多文件改动、测试用例编写
  - **Git 改动类操作**：解决合并冲突 / 变基冲突、分支合并与冲突善后等**会改动代码或仓库内容**的操作（`git status` / `log` / `diff` / `grep` 等只读排查除外，§5 前置核对照常由调用方自行执行）
  - **代码审查（分支审查 / 改动审查 / code review）**：即使同时触发了工作区的 `full-code-review` 等审查流程，也必须把代码审查派发给按配置选中的工具（审查场景权限自动为 `readonly`：agent 查实际通道的 schema 自行映射只读参数；涉及前后端多仓时可分别派发），**禁止只派内部 subagent 审查而跳过配置选中的工具**（不可达按 §2 处理：`self` 时调用方自己审、`ask` 时先问，见 §2）；审查后发现需要直接修复的问题，同样按本分工交由工具修改（非常简单的直接处理项除外）。
  - 所有后端代码与脚本开发（命中上面「非常简单」判定的除外——如后端机械注释/屏蔽，纯注释动作不算开发）
  - 真拿不准是否算「非常简单」时，默认委派；但**明显命中上面「非常简单」清单的（如纯文案改名、单处样式、显隐切换、临时注释/屏蔽一段代码加 TODO），属于已判定、不算拿不准，禁止以「不确定」为由外派**。

## 2. 工具选择、可用性与降级（仅在路由到委派后适用）

> **本节只服务于已判定要委派的任务。** 命中 §1「调用方直接处理」的任务根本不读 `ade`，因此不查缓存、不写缓存、不因缓存状态改变做法（§1 已先行判定）。

### 2.1 按名字查工具池 + 现场发现通道

**按场景读**：开发委派固定读 `ade.scenarios.develop`；审查分别读 `codeReview` / `uiReview`。缺该场景 → 按手册 §二点五的回退规则处理。**主写法**：`ade.tools` 是工具池（对象，key = 工具名，value = `{id, mcp, model, reasoningEffort, options}`），场景填**工具名字符串有序数组**；按名字查 `ade.tools[名字]` 取 `id`（引擎）/ `model` / `reasoningEffort`，权限按场景自动定（develop=write，codeReview/uiReview=readonly）。`"self"` 项 = 前面工具都不可达就调用方接手（审查场景 = 主代理自查）。数组**顺序即优先级**。池里的 `mcp` **只作通道优先提示、不作硬约束**。兼容形态：`{provider, model, reasoningEffort}` 能力声明项、含 `id`/`mcp` 的完整对象项也可混用，按自身定义直接用，无需迁移。

**关键区分（工具 vs 通道）**：配置声明的是**工具**（要哪个引擎 / 模型 / 强度），**通道是到达该工具的路径**，由 agent 按当前会话实际情况发现，不预设、不写死。同一工具可能有多条通道：

| 通道类型 | 例子 | 跳数 |
| --- | --- | --- |
| 直连 MCP | 本会话挂了 `codex-agent`，直接调 `codex-start` | 1 |
| CLI | shell 里调 `antigravity` 命令跑任务 | 1 |
| 嵌套委派 | T3Code 里让 antigravity 派 codex；A 工具调 B 工具再调 C 引擎 | 2 |
| 子代理 | 派一个 subagent 去驱动该引擎（若它能调到） | 1 |

**发现与选路**：对当前工具，列出本会话**实际能调到**的所有通道（工具清单 + 可用 CLI + 可嵌套的工具），逐个验证能否驱动该工具的 `id`（引擎）；**用哪个通道由 agent 自己判断，不预设优先级**，可用性缓存（§2.2）作参考。**链深上限 2 跳**——超过 2 跳的通道不试（防止 A→B→C→… 无限嵌套）。能驱动就派；调用失败按 §2.3 降级。池里写了 `mcp` → 该通道优先试，但调不到**不算该工具不可达**，继续试其它通道。

| 开关（可选；主写法由数组顺序 + `self` 表达） | 取值 | 语义 |
| --- | --- | --- |
| `onUnavailable`（缺则顶层） | `next`（默认） / `self` / `ask` | 某通道 / 工具不可用时：换下一个 / 调用方接手 / 停下询问 |
| `onExhausted`（缺则顶层） | `ask`（默认） / `self` | 所有工具都不可达时：停下询问 / 调用方接手（**`self` 必须显式给，禁止推断**） |

| 配置 | 做法 |
| --- | --- |
| `["codex-sol-high", "pi-flash-max"]`（工具名查池） | 按名字查池；先发现并试 codex 的通道，全不通 → 试 pi；都不通 → `onExhausted` |
| `["codex-sol-high", "self"]` | codex 任一通道可用就用；全不通 → 调用方接手 |
| `[{provider:codex,...}, "self"]`（兼容：能力声明，无池） | 同上，按 provider 现场发现通道 |
| `enabled:false` 的工具名 / 项 | 整项跳过，不发现通道、不试派 |
| 空 / 缺 `ade` 键 | 按工作区配置铁律带建议问用户一次，写回再用；**不设默认工具、不在技能里写死** |

**用户当次明确点名**（「用 pi 做」「必须 Codex」）→ 当作指定工具 / 引擎，跳过顺序与缓存直接发现其通道；失败按 §2.3 处理。

> **禁止现象即结论**：本会话工具清单里没有 `codex-agent`、或 `codex-start` 的 schema enum 不含配置模型，**都不等于"没有 codex 这个工具可用"**——先按上表找其它通道（CLI / 嵌套 / 子代理）、按 §3.1 处理模型 enum 特例，全都试过再判不可达。2026-12-16 T3Code 误报「没有 sol」即因只读了工具清单就下结论。

### 2.2 可用性缓存（按「工具名:通道」分块，跨会话）

**查完缓存自己定，不向用户申请**（2026-12-08 用户口径，仅在配置**显式给了 `self` 备用路径**时成立；`onExhausted` 默认 `ask`，命中 `ask` 必须停问）：读一次缓存就按 §2.1 走完——不停下、不抛选择题、不等授权，告知只需一句话。**配置为 `ask` 时本条不适用，必须停下询问。**

缓存文件：`<工作区根>/.ade-availability-cache.json`（建议进 `.gitignore`），**按 `工具名:通道` 分块**（不是只按引擎名——同一 codex 的 MCP 通道挂了、CLI 通道可能还能用）：

```json
{
  "codex:mcp-codex-agent": {
    "status": "unavailable",
    "retryAfterEpoch": "<用 date 命令换算，不要手填>",
    "retryAfter": "Dec 2nd, 2026 9:14 AM",
    "failedAt": "2026-12-10T18:00:00+08:00",
    "reason": "<错误原文>"
  },
  "codex:cli": { "status": "available" }
}
```

判定只看 `status` 与 `retryAfterEpoch`。旧按引擎名的块（如 `codex`）视为该引擎直连通道的历史记录，迁到 `codex:mcp-codex-agent`；旧 `.codex-availability-cache.json` 可删。**某通道的 `unavailable` 只封该通道，不代表整个工具不可达**——选路时跳过它、试同工具的其它通道。

**额度上限类错误会直接给出可重试时间**，优先原样记为 `retryAfter` 并换算 `retryAfterEpoch`；错误没给时间时用「失败时间 + 5 小时」兜底：

```bash
RAW="Dec 2nd, 2026 9:14 AM."  # 取 try again at 后面的时间（尾部句点可留着）
CLEAN=$(printf '%s' "$RAW" | sed -E 's/([0-9])(st|nd|rd|th)/\1/; s/[.,]$//; s/([0-9]{2})([[:space:]]*[AP]M)$/\1:00\2/')
RETRY_EPOCH=$(date -j -f "%b %d, %Y %I:%M:%S %p" "$CLEAN" +%s)
```

> 显式补 `:00` 是必需的：不传秒时 `date -j -f` 会沿用当前时间的秒数，导致缓存时间偏差几十秒。

- **禁止前置探活**：不要跑 `which codex` / `codex --version` / `pi --version` 或调 `models` 类工具当探活；缓存无记录即视为可用，直接用本任务试派。通道是否可达靠实际试派得出结论，不靠猜。
- **用户明确刷新**（「Codex 恢复了」「antigravity 能用了」）→ 清对应 `工具名:通道` 的缓存块（或置 `available`），不受缓存时间限制。

### 2.3 不可用时的降级动作

调用选中工具遇到**非业务代码层面的可用性故障**——订阅到期、鉴权失效、配额耗尽、网络/代理故障、MCP 服务未连接或崩溃——立即：

1. 解析错误里的可重试时间，按 §2.2 写进该工具缓存块（没给时间用 `date +%s` + 18000 秒兜底；`retryAfter` 记 `unknown, 5h fallback`）。
2. **一句话告知**，随即读 `ade.onUnavailable`：
   - `next`（默认）→ 先换同一工具的下一个通道；该工具所有通道都不通 → 换场景数组的下一项工具；无下一项 → 走 `onExhausted`。
   - `self` → 调用方立即接手做完，后续候选不试。
   - `ask` → **停下询问用户**，列清工具名 / 失败原因原文 / 可重试时间，给「调用方接手 / 等恢复重试 / 换另一个工具」三个选项；未回复不开工、不自行接手、不跳下一个。
3. **所有工具的所有通道都走完仍不可达**：场景数组末项是 `"self"` → 调用方自己接手（审查场景 = 主代理自查），一句话告知；没有 `self` → 按 `onExhausted`：`ask`（默认）→ **停下询问用户**，列出每个工具试过的通道与失败原因，未回复不开工；`self`（仅显式给出时）→ 调用方接手。
4. **`self` 只认配置里显式写的**（数组末项或行为开关），禁止自行推断；没有 `self` 且配置为 `ask` 时必须问，不许替用户决定。

**缓存到期复测**：`unavailable` 且已到期 → 下次委派任务时**用本任务试派一次**（不额外发探活任务）；成功则置 `available` 并继续委派，失败则刷新缓存（新时间优先，无则 +5h），本轮不再重试。

**复测每轮最多一次，禁止失败后连续重试**。审查类最终全部不可用：**只有配置显式 `self` 才由调用方自查**并注明「ADE 工具不可用，本次为调用方自查」；否则按配置路线不可达铁律停问，不许自行顶替。

**注意区分"客户端 3 分钟超时"**：报错 `timed out after 3m0s: context deadline exceeded` **不是工具故障**，不得标记 `unavailable`；改用异步工具组或对 pi 延长 `timeout_ms`。

## 3. 调用规范（按选中工具的 `id` / `provider` 分派，通道只决定怎么送达）

**通道只是送达方式，规格不变**：不论直连 MCP、CLI 还是经别的工具嵌套委派，派活内容（§3.2–§3.3 的 prompt 要求、§4 Skill 透传、§5 前置核对）完全一致。嵌套通道时，把「用哪个工具（provider）/ 模型 / 强度 / 做什么 / 什么权限 / 按哪个 Skill 执行」自包含地写给下游，并声明「你就是本次执行方，不需再向下委派」（§4.5），链深不超过 2 跳。

### 3.1 通用：模型与思考强度必从配置读（2026-12-10 用户口径）

**不再继承服务端默认值**——`model` 与 `reasoningEffort` 一律从选中工具项读（主写法：`ade.tools[工具名]` 池项；兼容形态：能力声明项 / 内嵌项），写进派活参数。**无论走哪条通道（MCP / CLI / 嵌套），模型与强度都是同一份值**：直接通道写进调用参数；嵌套通道写进给下游的指令（"用 codex xxx模型 xxx强度去做 xxx 事"），由下游执行时用同样规则落参：

| 工具 | 模型参数 | 思考强度参数 |
| --- | --- | --- |
| Codex | `model` | `reasoningEffort` → `model_reasoning_effort` |
| pi | `model` | `reasoningEffort` → `thinking` |

配置缺 `model` → 按缺项铁律问用户，不猜、不继承服务端默认。其它工具按同样的映射思路：配置统一用 `model` / `reasoningEffort`，调用时翻成该工具的参数名。

**Codex 的 `model` 特例（2026-12-15 用户口径：必须能调配置指定的模型，含不在 per-session enum 里的模型）**：`codex-start` 的 per-session `model` 有 MCP enum（本地 `mcp-agents` 当前只收 `gpt-6.2-astra` / `gpt-5.6-terra`），与 MCP **启动参数** `--model`（写在 workspace 的 `mcp_config.json`，无 enum 校验）是两条独立通道。配置 `model` 的落参规则：

| 配置 `model` 状态 | 做法 |
| --- | --- |
| 在 `codex-start` schema 的 `model` enum 内 | 显式传 `model` |
| 不在 enum，但等于 MCP 启动配置 `--model` 的值 | **不传 `model`**，继承启动默认——实际跑的就是配置指定的模型，不算违反「从配置读」 |
| 既不在 enum、也不等于启动默认 | 按配置路线不可达铁律**停问**，禁止自行换模型名 |

enum 与启动值都从当前 MCP 现场读（schema / `mcp_config.json`），不在技能里写死。`reasoningEffort` 照旧从配置读并直接传（Codex enum 当前为 `medium`/`high`/`xhigh`/`max`）。

### 3.2 Codex（工具 `codex-start` / `codex-reply-start` / `codex-status` / `codex-result` 等）

1. **默认走异步工具组**（避免撞客户端 3 分钟超时）：
   - 新任务：`codex-start`（`cwd`、`prompt`、`model`（按 §3.1 Codex 特例决定是否传）、`model_reasoning_effort`；权限按场景自动定，查 schema 映射只读参数）→ 返回 `jobId` / `threadId`。
   - 追问 / 补充 / 验收打回：复用同一 `threadId` 调 `codex-reply-start`。
   - 代码审查：`codex-review-start`，或 `codex-start` + 配置 `access: readonly`（查 schema 映射只读参数）。
   - 轮询取结果：`codex-status`（`jobId` + 上次的 `cursor`，`wait_ms` 最大 60000）到终态，再 `codex-result`（`jobId`）。
   - 仅确定 1 分钟内完成的极短任务可用阻塞式 `codex` / `codex-reply` / `codex-review`。
2. **参数坑（实测 2026-11-27）**：`sandbox` 必填且在 `args` 里；`codex-status` 的 `wait_ms` ≤ 60000；`allow_subagents` 只在新建会话时定、中途不可改。
3. **子代理开关 `allow_subagents`**：默认关，唯一生效方式是新建会话时显式传 `true`（不要改 `~/.codex/config.toml`，会被隔离配置覆盖）。**开启**：L2/L3 多维审查、大范围或高风险改动、需要独立视角互相校验；**不开**：单点小任务、只读快查、维度单一审查。能力边界：子代理共享 sandbox，**拿不到 MCP / 外部工具**，影响面检索仍靠 `git diff` + grep。
4. **派活 Prompt（产品经理口吻）**：写清需求背景与目标、目标仓库/文件范围、明确验收标准、禁止项与约束（不改无关代码、不擅自加兜底等）。

### 3.3 pi（工具 `pi` / `pi_reply` / `pi_send` / `pi_running` / `pi_sessions`）

1. **新任务**：`pi(prompt, cwd, model, thinking)` → 阻塞返回最终答案 + `[session: id]`，追问用 `pi_reply(session, prompt)`。
2. **`prompt` 必须自包含**——pi 看不到本对话，文件路径、目标、约束、产出格式全写进去。
3. **只读审查**：按配置 `access: readonly` 读 Pi MCP 的 schema，决定传 `tools` 白名单还是 `no_tools`，不在技能里写死具体值；`cwd` 用绝对路径。
4. **传输**：默认 `rpc`（运行中可用 `pi_send` 插话 / 排队 / 中止，用 `pi_running` 查正在跑的 turn）；`print` 跑起来够不着。长任务用 `rpc` + 必要时调大 `timeout_ms`。
5. **无权限系统**：默认工具集能改文件、跑 shell（以用户身份在 `cwd` 内），只读任务务必按第 3 条限制。
6. **模型/思考强度**：从配置读；pi 的 `thinking` 取值 `off/minimal/low/medium/high/xhigh/max`，`model` 用 `pi_models` 列出的 id（但**不要拿 `pi_models` 当探活**，只在需要确认模型 id 时读）。

### 3.4 交付与验收

工具完成后，调用方先核对改动摘要、diff 或验证结果；不达标用同一会话/线程打回（Codex `codex-reply` / pi `pi_reply`），确认满足需求后再简洁汇报给用户。

## 4. Skill 透传委派（命中其他已有或新增 Skill 时）

当用户请求命中了其他具体执行类 Skill（`full-code-review`、`development-guardrails`、`test-case-authoring`、`resolve-merge-conflict` 或未来任何编码/审查类 Skill）时：

> **先按 §1 路由**：若任务本身属于 §1「非常简单、调用方直接处理」，直接自己做掉收口——不透传、不派工具、不查缓存。下面各条只针对路由到委派的任务；其中**工具不可用按 §2 配置开关处理**：`self` 时调用方读 Skill 正文照做、不透传不派；`ask` 时先停下问用户，未回复不开工。

1. **委派成功时调用方不自己动手**：只负责识别命中的 Skill、确认范围与验收标准，**不要自己按 Skill 正文去执行写代码或审查**（§1 直接处理项除外；工具全不可用时按 §2 自己做）。
2. **Skill 透传**：
   - **Skill 在工作区内**（如 `<workspace>/.agents/skills/<name>/SKILL.md`）：在派活 `prompt` 里给该 `SKILL.md`（及涉及的 `references/`）的**绝对路径**，要求工具**先完整读取并严格按其中的步骤、红线与交付标准执行**。
   - **Skill 在工作区外**（工具的沙盒可能读不到）：调用方读后把关键流程、约束、验收标准提炼进 `prompt`。
3. **禁止重复执行（事前直派、事后不补派）**：正常任务一开始就直接派给工具，不要自己先做一遍（也不要派了工具再开内部子代理重复做同一份）。**自己已经处理完的直接收口**，不要为凑流程补派复查（用户明确要求复审 / 返工除外）；工具全不可用、按 `self` 由调用方接手做完的同样如此，缓存到期后也不补派。
4. **按 Skill 标准验收**：交付后对照该 Skill 的交付物与验收项核对；不达标复用同一会话/线程打回。
5. **透传时显式声明角色**（防 §0 死锁）：`prompt` 里写一句「**你就是本次被委派的执行方，本会话不需要再向下委派**」。光给 Skill 路径不够——执行方读到 §1 仍可能停手要权限。

## 5. 派活前的三项前置核对（避免派出去才发现干不了）

派一个涉及具体代码/分支的任务前，**调用方先自查这三条**，成本各 30 秒，能省一整轮往返：

| # | 核对什么 | 怎么查 | 不核对的后果（实测） |
| --- | --- | --- | --- |
| 1 | **目标分支是否包含前置依赖** | 需求有前置单时，在目标分支上 `grep` 依赖引入的字段/方法/接口是否已存在 | 2026-11-27 开发 TAPD 1003552（基于生产线拉的干净分支）时，基线缺前序单 #1003543 加的 `cancelReason`/`cancelTime`/`cancelUser` 三个字段，工具改到一半发现按规格改必然编译不过，白跑一轮 |
| 2 | **分支 / worktree 是否真的建好、工作区是否干净** | `git -C <worktree> status --porcelain` | 派出去才发现 worktree 不存在或带脏改动 |
| 3 | **引用的行号是否还有效** | 基线变过就重新 `grep -n` 定位，别把旧行号写进 prompt | 基线重建后方法行号从 7582 漂到 7617，旧行号会让工具先去纠错而不是干活 |

> 依赖缺失时**不要**让工具「先凑合改一版」：要么把前序改动并入基线（`reset --hard` / `merge`），要么等前序合入生产线再开工。
