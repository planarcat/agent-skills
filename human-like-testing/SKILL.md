---
name: human-like-testing
description: "Human-like testing ONLY (no fixes): Agent operates a real browser like a real user (headed, or headless via agent-browser for one-off runs) (look-snapshot → decide → click/type), explores and exercises the app, collects evidence (console/network/DOM), judges each scenario pass/fail, locates the failing layer, and delivers an evidence-chain test report with suspected root causes and fix directions — but never modifies any code. **Test accounts (lazy-init): read the `testAccounts` array in `Docs/工作区配置.json` first; if the needed role is missing, ask the user for it, append it to that array (keep valid JSON) immediately, and reuse it next time — never guess or self-register an account, never echo credentials into reports.** Use when user says 类人测试, 像人一样测试, 测一下, 自测, 点一遍验收, 测试报告, 验收一下, human-like testing, exploratory testing. Bootstrap rule: read the workspace 测试环境卡 first; if absent, bootstrap one interactively. Not for writing test cases (use 测试用例编写), impact audits (use 影响面终审), or code fixes (user decides next step after the report)."
---

# 类人测试（有头浏览器实时操作 + 证据链测试报告，只测不修）

一句话定位：Agent **像真实用户一样**操作有头浏览器——边看边点、逐场景测试、取证、判定通过/不通过；发现问题**停在报告**（含疑似根因与修复建议方向），**不改任何代码**。交付的是**证据链测试报告**，不是口头保证。

## 硬边界（本 skill 不做的事）

- **不改产品代码**：发现 bug 只记录证据与定位，修复由用户决定后续走向
- **不写测试用例文件**：固化用例属于 测试用例编写；本 skill 只在报告里建议哪些场景值得固化
- **不搭测试框架**：不新增依赖、不加配置，只为测试需要的临时 mock 在会话内注入、用后即弃

## 与其他 skill 的分工

| 场景 | 用谁 |
|:---|:---|
| 写测试用例 / 红灯验收 / 测试驱动调试 | 测试用例编写 |
| 改完代码出影响面与回归清单 | 代码审查（影响面与回归） |
| 看完报告后要改：原因分析、修改方案 | 改动建议 / 方案（讨论阶段） |
| **把目标画面调出来 / 截图**（到画面之前） | `视觉路径记忆`（`visual-route-memory`）：装了就先查卡复用进入状态 + 走最短路径；没装不影响 |
| **像人一样操作页面，测试并出报告** | **本 skill**（执行层默认 `agent-browser` 无头驱动，复杂手法回退 Playwright 常驻模式） |
| 测试中调到的接口要留证 / 以后做 mock | `接口快照`（`api-snapshot`）：按它落盘请求+响应（脱敏、追加版本） |

---

## 第 0 步：读「测试环境卡」（启动必做，跨工作区通用件）

本 skill 方法与项目无关；项目差异全部收敛在一张环境卡里。查找顺序：

1. 工作区根 `AGENTS.md` / `CLAUDE.md` 的「类人测试」章节
2. `docs/testing/测试环境卡.md`（或 `Docs/` 下同名文档）
3. 都没有 → **现场摸底生成**（起服务、看登录、试取证），请用户确认后落卡

环境卡七项，缺一先补齐再开测（**只写"从哪取"，不写明文凭据**）：

```markdown
## 测试环境卡
- 启动：<起 dev 的命令与前置条件>
- 地址：<dev URL / 应用启动方式>
- 登录与凭据：
  - 方式：<表单 / SSO / 短信验证码 / 扫码>
  - 账号：读 `工作区配置.json` 的 `testAccounts`，按 `role` / `end` 选（**缺哪条问用户要哪条**，要到写回 json，下次直接用）
  - 验证码：<交还用户手输 ｜ 测试环境固定码 ｜ 关闭校验>
- 页面形态：纯 Web / Tauri / Electron / 其他混合壳
- 桥接 mock：<如 @tauri-apps/api/mocks 的 mockIPC；无则写"无">
- 取证：<console/network/DOM 怎么拿；混合壳注明哪层可拿>
- 沉淀：<踩坑记录落点>
- 复用工具：<常驻浏览器指令服务地址 / profile 目录 / 无 —— 见 `references/常驻浏览器.md`>
```

## 第 0.5 步：先确认被测页面跑的是**这次改的代码**（没确认就别下结论）

最高频的假结论来源：页面打开的是测试环境域名 / 别的 worktree，「修复没生效」其实是你在测旧代码。开测前 30 秒做四次校验，任一不过就先解决环境再测：

| # | 校验 | 怎么查 |
|:--|:--|:--|
| 1 | 页面地址是**本地 dev 端口**（不是测试环境域名） | 看地址栏；需求 worktree 的端口规则读工作区配置 |
| 2 | dev server 服务的是**当前 worktree** | 查进程工作目录 / 启动参数里的 `cd` 目标，不看 pm2 表格的 cwd 字段（它常显示启动时的目录） |
| 3 | 页面加载的源码**含本次新增符号** | `curl http://localhost:<port>/src/<改过的文件>` 后 grep 新函数名 / 新文案 |
| 4 | 改完文件页面确实变了 | 保存后看 HMR 是否热更（不必重启浏览器）；没热更就刷新页面再看 |

**判定纪律**：上面四条没全过，**任何「没生效 / 有 bug」的结论都不成立**——先按上表排环境，再复测。同样，测试环境域名下的对照只能作为「旧行为基线」，不能用来判修复是否生效。

## 调出目标画面之前（先复用手法）

装了 `视觉路径记忆`（`visual-route-memory`）就**先按它走**：读工作区视觉路径卡的索引 + 命中的那一个画面文件 → 复用进入状态（不重新登录）→ 走最短入口直达 → 按展示动作把画面调出来 → 核对就位判据 → 按取证设置截图。没装这个技能就按上面的环境卡现场摸底，不影响本技能执行。

**边界说明**：复用的是「怎么把画面弄出来」的**手法**，不是绕过界面造状态，也不是把上次的结论搬过来。最短入口（地址栏敲路由、直接打开文件、带启动参数起程序）是真实用户也能做的进入方式，不违反下面的「路径与用户一致」；该标准管的是**画面出来之后**的测试操作（走 UI 入口、填表单，不直调接口改 store）。**判定与结论一律本次现做，卡里只留手法。**

**环境卡 vs 路径卡分工**：环境卡管「这个环境是什么、怎么起服务、地址与账号从哪取、取证通道有哪些」——环境级，一次配好；`视觉路径记忆` 的路径卡管「具体某个画面 / 模块怎么进、按钮在哪、怎么点、截图怎么截」——操作级，按画面累积。两者不互相复制值；账号密码仍只在 `工作区配置.json` 的 `testAccounts`。

## 测试账号（读 `工作区配置.json` 的 `testAccounts` · 懒初始化 · 2026-10-20 用户口径 / 10-22 改）

**账号是 `工作区配置.json` 的 `testAccounts` 数组的一部分**（2026-10-22 起配置拆成 json 存值 + md 存规矩）——**一条 = 一个身份**：

```json
"testAccounts": [
  { "role": "factory-worker", "end": "F", "username": "<账号>", "password": "<密码>", "desc": "工厂端操作员，只看自己车间", "since": "YYYY-MM-DD" }
]
```

**流程（懒初始化，一步不多）**：

1. 开测前先读 `testAccounts` —— **里面已有需要的身份就直接用**，不再问
2. **没有这条身份 → 问用户一句**："这次要测 <场景>，需要 <某身份> 的账号，给我一个"——**只问当前需要的那条**
3. 用户给了 → **立刻追加进 `testAccounts` 数组**（保持合法 JSON，写完自检一次可解析；下次直接读，不用再问）→ 当次就用
   （**缺项铁律同样适用**：可以建议，不许自己拍值先写后干——见 `工作区配置`）
4. **不做的事**：不预置身份清单、不猜账号、不走注册流程造账号、不在报告与截图里复述密码

**为什么按 `role` 分**：权限差异类 bug（如「操作员不该看到批量下载按钮」）必须用低权身份测——所以**一个身份一条，用到哪个补哪个**，不预先规划。
**一条底线**：只收**测试环境**的号，生产 / 真实个人账号不入配置。

---

## 任务卡：三句话

```text
任务：<测什么，一句话>
环境：<分支或 worktree + 启动方式>
验收：<可判定的通过标准，多个场景就列场景清单>
```

判据示例：「Tab2 激活时列表只含 Tab2 数据，连切 20 次仍正确」「提交后列表出现新行且无 console 报错」。不接受「看起来正常」。没有判据时，与用户对齐后再开测；确属探索性测试（用户就是要你随便点找问题），在报告里注明「探索性」并列出走过的路径。

---

## 类人三标准（全程自检）

1. **决策在线**：每一步看页面实际状态（snapshot）后决定，不回放预写脚本
2. **感官真实**：读真实渲染结果（DOM/截图/控制台/网络），不读代码猜、不直调内部接口造状态
3. **路径与用户一致**：走 UI 入口点按钮、填表单，不绕过界面改 store/调接口

## 感官五件套

| 通道 | 用途 | 纪律 |
|:---|:---|:---|
| snapshot（可访问性树） | 主眼：每步操作前后看结构 | 主通道，文本快照优先于截图 |
| screenshot | 视觉专用：画布内容、布局错位、图片图表 | **禁止只靠截图判数据归属** |
| console_messages | 报错、警告、未捕获 rejection | 每个场景取证必查 |
| network_requests | 响应体对不对、到达顺序、旧请求是否取消 | 每个场景取证必查 |
| evaluate | 读 DOM 文本/属性、JS 状态，精确断言 | **数据归属一律 DOM 断言** |

- 等条件不 sleep：用条件等待，断言前确认相关响应已真正到达（防假绿）

---

## 执行层选型：agent-browser 还是 Playwright（2026-11-13 用户口径）

本 skill 的**目的不变**（类人探索 + 证据链报告），但执行层现在有两条路，**默认走第一条**：

| 情况 | 执行层 |
|:---|:---|
| 一次性「点一遍、取证、出结论」；跑完就结束 | **`agent-browser`**（全局 CLI，命令级驱动 headless Chrome，不写脚本、不往仓里加依赖） |
| 需要固定复杂手法（粘贴上传 / 拖拽 / 精确定时）、多步脚本化、要复用登录态跑多轮 | Playwright 常驻模式（下一节） |
| 要可重复跑、带断言的门禁 | 两者都不用 → Vitest（组件级）或明确向用户申请 |

**agent-browser 核心循环**：`open → snapshot -i → click @eN → snapshot -i`；ref 会随导航/DOM 变化失效，每次动作后重新快照。**每条命令带 `--session`**（详见 `agent-browser` 技能）。

**硬边界**：不做断言框架、无并行 / 报告、不进 CI / `pnpm check`，也**不要**把它或 `@playwright/test` 装进项目仓。

**已踩过的坑（0.43.0 实测，直接背下来）**：

1. **ant-design RangePicker 驱动不了**：`fill` 对受控 input 无效、点开后键盘输入被面板抢焦点、`Control+a` / `Meta+a` 都清不掉。→ 用 `evaluate` 点预设项（`.ant-picker-presets li`）或点 `.ant-picker-cell[title="2026-01-01"]`；更省的是跳过 UI 造数，直接 `evaluate` fetch 同一接口确认数据分布。
2. **禁用按钮上的 antd Tooltip 不响应 hover / mouse move**。→ `evaluate` 向按钮 `parentElement` 派 `mouseenter` + `mouseover`，再读 `.ant-tooltip-inner`。
3. **弹窗 DOM 残留会让后续所有点击报「被 `div.ant-modal-wrap` 覆盖」**。这是它的价值（直接告诉你被谁挡住），但业务弹窗（绑定提示 / 授权提示）要先关掉；关掉后 `display:none` 的 wrap 留在 DOM 不影响点击。
4. **`evaluate` 在页面全局作用域执行**：同名 `const` 二次声明直接 `SyntaxError`。→ 一律包 `(()=>{ ... })()`。
5. **`get box` 默认不是 JSON**；要坐标就用 `evaluate` 算 `getBoundingClientRect()` 中心。
6. **列表显示 0 ≠ 后端无数据**：前端默认筛选（如「近 3 天」）会挡掉数据。→ 先 `evaluate` fetch 同 URL 换宽范围确认总数，再决定 UI 怎么改。

**取证首选**：`network requests --json` 里的 `postData`（提交了几条、带没带 shopId 这类结论直接拿它）；`a11y` 内嵌 axe-core 可直接出无障碍 violation。

> 完整命令速查、等待策略、坑位清单与验收流水模板：读技能 **`agent-browser`**（跨项目共享，含「实测坑位」一节）；遇到新坑、新卡点、新手法，**回写到它的「实测坑位」**，别只留在对话里。

---

## 会话复用：浏览器只启动一次（2026-11-12 用户口径）

**不要每个脚本重新 `launch` + `close`**——那不是「重置状态」，是白丢登录态与已到达的画面。默认做法：

1. **持久化上下文**：`chromium.launchPersistentContext(<profile 目录>, { headless: false })`，登录一次后 cookie / localStorage 随 profile 保留，后续脚本直接复用；
2. **状态重置靠导航**：`goto(目标路由)` / `reload()` / 改 hash，必要时清业务缓存（不是清浏览器）；
3. **HMR 生效**：dev server 热更新会自动推到已开页面，改完代码**刷新一次**即是最新逻辑，不需要重启浏览器；
4. **只有任务结束才关**：中途脚本进程退出不影响浏览器（见下条常驻模式）。

**常驻模式（推荐，脚本进程不再持有浏览器）**：起一个长驻 node 进程持有浏览器，暴露本地 HTTP 指令通道（`goto / reload / hash / text / click / fill / paste / eval / shot / requests`），测试脚本改成 `curl` 发指令。模板与坑见 `references/常驻浏览器.md`，要点：

- 账号由**服务端读工作区配置**，命令行与脚本里不出现明文密码；
- `requests` 指令保留最近请求（含 POST body）——「提交了几条、字段是什么」这类结论直接查它，比截图硬；
- **Playwright 版本必须与浏览器版本匹配**：拿旧版 Playwright `connectOverCDP` 连新版 Chrome 会握手卡死，宁可让服务自己 `launchPersistentContext`；
- 常驻进程与 profile 目录写进环境卡「复用工具」项，下次直接接上。

## 常用控件操作手法（写进手法库，不重复摸索）

| 场景 | 手法 |
|:--|:--|
| 上传组件没有 `input[type=file]`（只支持粘贴） | 在页面里构造 `new DataTransfer()` + `new File([bytes], name, {type})`，dispatch `new ClipboardEvent('paste', { clipboardData: dt, bubbles: true })`；**dispatch 到真正挂监听的容器**（常是内层 `contenteditable` div，不是外层包裹层） |
| ant-design 下拉选项点不到（提示 not visible） | 用 `:not(.ant-select-dropdown-hidden)` 选中当前下拉，或按 `.ant-select` 索引 `nth(i)` 定位；label 文本常在 sibling，不在 select 内 |
| 全局提示弹窗挡住点击 | 操作前循环点掉 `.ant-modal-close`，或按提示文案先处理 |
| 异步上传 / 保存 | 优先等「接口响应到达 / 落库字段出现」，固定 sleep 只作兜底；结论必须来自接口或 DOM，不来自等待 |

## 测试循环（每个场景走一遍）

```
1. 明确该场景的通过判据
2. 像人一样操作：按真实用户路径走 UI（复现路径优先，再走正常路径）
3. 取证三件套：console + network + DOM（缺一不下结论）
4. 判定：通过 / 不通过
   不通过 → 分层定位：接口对 UI 错=前端；接口错=后端（只定位，不修）
5. 稳定性确认：换操作路径 / 边界条件（反向时序、连点 20 次、直接进目标页）
   复测 1~2 次，确认问题非偶发、通过非侥幸
```

单场景最多 3 轮重试，仍无法判定就在报告中如实标注「无法稳定复现」及已试路径。**不进入修复环节**。

**判据优先级（2026-11-12 补）**——同一个场景可能有多种取证方式，按下表选最硬的那种，报告里注明用的是哪一种：

| 结论类型 | 首选判据 | 说明 |
|:--|:--|:--|
| 提交了什么 / 几条 / 字段值 / 顺序 | **请求体（network POST body）** | 保留 request log；必要脱敏后进报告或接口快照 |
| 列表归属 / 文案 / 状态标签 | **DOM 断言** | 截图不看数据归属 |
| 图案有没有、位置对不对、布局错位 | **截图** | 视觉结论才用截图，并配同一画面的正常对照 |
| 接口对不对 | 响应体 + 状态码 | 接口错＝后端/契约，UI 错＝前端，只定位不修 |

## 稳定性条款

- **确定性复现 > 手速碰运气**：竞态/时序类用固定节奏操作序列（evaluate 驱动）重放，不靠快速点击赌概率
- **环境基线固定**：端口、测试账号、数据状态；多会话并行时相互隔离
- **选择器抗演化**：优先 `data-testid`/语义文本；发现易碎选择器**写进报告的「建议补 testid 清单」**，不直接改代码

## 防作弊条款（硬性）

- 禁止放宽判据、跳过场景、减少取证来「凑通过」
- 不通过就是不通过，如实报告；用户审的是证据，不是结论

## 混合壳降维原则（Tauri / Electron）

能降维就降维——同一问题在哪层能复现就在哪层测、就在哪层记录：

1. **Web 层（主战场，~80% bug）**：mock 桥接（Tauri 用 `mockIPC`），浏览器自动化直打 dev URL
2. **Webview 层**：需要真实桥接时开 devtools / 远程调试（CDP）
3. **原生壳层**：窗口/对话框/托盘等特有行为才下沉，OS 级自动化或官方 WebDriver 方案，取证靠日志+截图

---

## 测试报告模板（收尾必交付，落点按环境卡「沉淀」项）

```markdown
# 类人测试报告：<任务一句话>

- 环境：<分支/worktree、地址、测试时间>
- 任务 / 验收判据：<任务卡回显>

## 结果总览
| 场景 | 判据 | 结果 | 备注 |
|:---|:---|:---|:---|
| <场景1> | <判据> | ✅ 通过（复测 N 次） | |
| <场景2> | <判据> | ❌ 不通过（复现 M/2 次） | 详见问题记录 |

## 问题记录（每个不通过场景一份）
### 问题 N：<一句话现象>
- 操作路径：<怎么点出来的>
- 证据：
  - 网络顺序：<关键请求时序与响应体要点>
  - 控制台：<报错原文，或"无">
  - DOM 对比：<期望 vs 实际>
- 分层定位：<前端 / 后端 / 需要更多信息>
- 疑似根因：<一句话推测 + 依据>
- 修复建议方向：<不改代码，只给方向，如"疑似竞态，建议请求序号守卫或 AbortController">

## 建议（可选）
- 值得固化回归的场景：<列场景，交 测试用例编写>
- 建议补 testid 的位置：<列元素，不直接改>

## 结论：<整体判定 + 遗留与风险>
```

## 质量检查（收尾自检）

- [ ] 环境卡已读（或已现场生成）
- [ ] **被测页面确认加载的是当前分支 / worktree 代码**（地址是本地端口 + 源码能搜到新符号，见第 0.5 步）
- [ ] 每个场景判据先于测试
- [ ] 三件套取证完整，缺一未下结论（console 每个场景都要看一眼，不是只看一次）
- [ ] 数据归属用 DOM 断言；入参 / 条数类结论有请求体留证
- [ ] 未通过场景已复测确认非偶发；通过场景至少走过一次反向 / 重复路径（不只一遍正向）
- [ ] 探索性测试已在报告标注，并列出走过的路径
- [ ] **未改任何代码**（含 testid、配置、依赖）
- [ ] 测试报告已按环境卡「沉淀」项落盘，并在汇报里给了路径
