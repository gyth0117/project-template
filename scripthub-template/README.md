# ScriptHub（#7）— 轻量脚本开发与脚本库管理

一个**技能载荷**模板，不是安装器、也不是项目骨架。它给一个 agent 装上一条轻量流水线：

```
S1 需求澄清 → S2 检索脚本库 → S3 读 lessonlearnt → S4 开发 → S5 自审+独立审查 → S6 评估并测试 → S7 知识沉淀
```

面向**小脚本 / 功能简单的应用**（Python 单文件工具等）。相比 `#5`/`#6` 的 SDD 工作流，
它砍掉了章程、规格、计划文档、worktree；**保留**独立审查（subagent）、实测验证与知识沉淀。

⚠️ **不要把本模板装给 Codex**：它是给目标项目/目标平台用的技能载荷，`SKILL.md` 直接可读，
不需要放进 `~/.codex/skills` 或 `~/.agents/skills`（装了反而会与 SDD 工作流的技能互相命中）。

## 目录结构

```
scripthub-template/
├── SKILL.md                 # 技能本体：7 步流程 + 落点规则 + 协议注册表 + §5 按需加载清单
├── reference/               # 细则与协议 guideline（按需加载）
│   ├── README.md            # 维护说明：怎么新增协议 / guideline 该写什么
│   ├── versioning.md        # 第二版起的版本管理细则
│   ├── lessonlearnt.md      # lessonlearnt 的写法（格式）
│   ├── zentgui-action.md    # 协议 guideline：占位，待你填
│   └── automated-json-task.md  # 协议 guideline：占位，待你填
├── preference/              # 用户偏好（主观）
│   ├── README.md            # 偏好怎么加、与 reference/ 的分工
│   └── python.md            # Python 偏好：脚本顶部配置区
├── AGENTS.md                # Codex 入口（说明这是载荷、别装进 Codex）
└── README.md
```

## 目标项目里的落地结构（由技能首次运行时 bootstrap）

```
<目标项目>/scripthub/
├── index.md                          # 脚本索引（S2 的检索入口）
├── readme/<脚本名>.md                 # 每个脚本的用法说明（多脚本工程只写一个 <工程名>.md）
├── requirement/<脚本名>_requirement.md # S1：逐轮问答记录 +（结尾追加）完整需求
├── scripts/                          # 第一版直接落这里；后续版本的迭代区是 scripts/tmp/
├── lessonlearnt.md                   # 经验索引（一行一条）
└── lessonlearnt/<编号>_<记录名>.md     # 经验明细（需要时才加载）
```

## 依赖

- 无外部依赖；**不需要 git**，也不要求任何系统未预装的工具（版本管理只用文件命名完成）
- 由支持 markdown 技能的平台加载 `SKILL.md` 即可（Codex / Claude Code / TRAE / 其他）

## 安装

**拷贝式**（没有安装器）：

1. 把 `SKILL.md` 放到目标平台的技能目录里（**不要**放 Codex 的技能目录，见上方警告）
2. 把 `reference/` 与 `preference/` 放在 `SKILL.md` 同级（`SKILL.md` §3/§5 按相对路径引用它们）
3. **填入真实 guideline**：`reference/zentgui-action.md` 与 `reference/automated-json-task.md`
   现在是占位骨架——不填的话，技能会在遇到这两个协议时停下来问你（这是刻意的安全行为）
4. 目标项目里不需要预建 `scripthub/`：技能首次运行会 bootstrap 出空骨架

## 必须知道的设计点

1. **两级 lessonlearnt**：`lessonlearnt.md` 是一行一条的索引（S3 只读它）；
   命中相关条目才加载 `lessonlearnt/<编号>_<记录名>.md` 的细节，避免一次性灌进上下文。
2. **轻量版本管理（无 git）**：**第一版直接落 `scripts/`**（不带版本号）：单脚本无依赖 → `scripts/脚本.后缀`；
   带依赖 → `scripts/脚本名/`；多文件工程 / 多脚本 → `scripts/工程名/`。
   **出第二版才启用 `scripts/tmp/`**（`脚本_v2.后缀`、`文件夹_v2/`、多脚本用"脚本分支"）。
   你说"验收通过"= 验收最后一个版本，"v3 验收通过"= 只验收 v3；验收落地后 `tmp/` 里
   **版本号 ≤ 被验收版本**的那些版本删除；完整规则在 `reference/versioning.md`。
3. **协议注册表集中在 SKILL.md §3**：要移植到别的平台、加别的私有协议，只改那一张表 + 往
   `reference/` 放文件，不用翻遍全文找散落的规则。
4. **按需加载**：`SKILL.md` 只放流程与"什么时候读哪个文件"（§5 是加载时机的唯一出处）；
   细则正文全在 `reference/`，用户偏好在 `preference/`——避免同一规则两处措辞打架。
5. **S1 只产出一个 requirement 文件**：逐轮问答记录 + 结尾追加的完整需求；**用户明确说"需求已经全部澄清清楚"
   S1 才算完成**，此时才把临时脚本名改成正式脚本名。

## 与 #5/#6 的关系

| | #5/#6 SDD 工作流 | #7 ScriptHub |
|---|---|---|
| 适用 | 多模块、有契约、需要门禁与协作 | 小脚本、单文件工具、简单应用 |
| 文档 | 章程 / spec / plan / tasks / exec-plan | 无计划文档，直接改代码 |
| 隔离 | git worktree | `scripts/tmp/` 版本目录 |
| 验证 | verification-before-completion + 报告 | 实跑证据（同样不裁） |
| 沉淀 | `solutions/` + `ce-compound` | `lessonlearnt.md` + 明细（同样不裁） |

超出适用范围时（多模块、接口契约、跨系统改动），技能会主动建议改走 SDD 工作流。

## 版本

- 1.2.0（2026-10-17）：S1 合并为**单个** `requirement/<脚本名>_requirement.md`（问答 + 完整需求；确认阶段可回退）；
  S2 情况 1 收尾：提问时先把结论追加到需求文件末尾，用户确认可复用才删文件、说不能复用则**只撤掉那段结论**；
  S1 每问给 2–3 候选 + 推荐 + steel man；S4→S5→S6 自动串联并各限 3 轮、
  耗尽停下请用户决策，S6 通过后交用户在自有环境验收；readme **不写版本历史**、多脚本工程只写一个 `<工程名>.md`；
  删除 `reference/index-readme-format.md`（写法并入 `SKILL.md` S7）；`preference/README.md` 承接偏好写法（不做两级加载、保持简短）；
  验收落地后删除 `tmp/` 里版本号 ≤ 被验收版本的版本
- 1.1.0（2026-10-16）：S1 改为"设计树 + 前沿一轮问完"并落两份 requirement 文件（需用户确认才算完成）；
  S2 情况 3 改为进入 S3；S5 增加独立审查（subagent，两个都过才算过）；S6 先评估可跑性、不可跑则显式说明；
  S7 门槛写进 SKILL.md 且**写入需用户拍板**；新增 `preference/` 与 `reference/index-readme-format.md`；
  `SKILL.md` 不再放细则摘要（只留加载时机）；**第一版直接落 `scripts/`**，第二版才用 `tmp/`
- 1.0.0（2026-10-16 入库）
- `reference/` 两个 guideline 为**占位**，真实协议内容待填（填前技能会拒绝猜测语法）
