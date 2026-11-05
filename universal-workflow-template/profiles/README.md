# profiles/ — 领域特化扩展包

本目录是 universal-workflow **profile 机制的权威规范**（manifest schema 与合并语义以本文件为准），
同时承载具体 profile 扩展包。通用核心（WF.md / gates.md / skills / agents / templates）不含任何
领域内容；领域行为全部通过 profile 在运行时注入。

## 概念模型

```
通用核心（不含领域内容，留显式扩展点）
        ↑ 运行时合并（仅上下文，不落盘）
profile 扩展包（manifest.yaml + 扩展文档 + 领域资产）
        ↑ 声明激活
项目级配置 .fusion/profile.yaml（active_profiles 列表）
```

- **扩展点**：核心定义中显式预留的注入位置——词表取值（append）、S7 步骤序列（`sequence_append`）、
  G6.m 冻结条件（`extra_freeze_condition`）、新门禁注册、各 stage/gate 的文档增量
- **索引型 manifest**：manifest 只声明"扩展点 → 文档路径"映射与少量结构化增量；长内容放独立
  markdown 扩展文档。合并在**概念层**发生——AI 同时读核心定义与扩展文档并同等遵循，无需文本 patch
- **扩展文档按消费者组织**：`docs/stages/`（stage 技能开工自取）、`docs/gates/`（router 派发
  reviewer 时整体内联）、`docs/references/`（随需引用）

## 目录约定

```
profiles/
├── README.md                  # 本文件（机制规范）
└── <profile-id>/
    ├── manifest.yaml          # 扩展索引（schema 见下）
    ├── agents/                # profile 注册门禁的 reviewer 定义
    ├── scripts/               # 领域脚本资产
    └── docs/
        ├── stages/            # S1~S8 各阶段扩展文档
        ├── gates/             # G1~G7 各门禁 checklist 增量
        └── references/        # 参考文档（随需引用）
```

安装到目标项目后位于 `.fusion/profiles/<profile-id>/`。

## 项目级配置 `.fusion/profile.yaml`

```yaml
active_profiles: [hw-test]    # 纯软件项目为 []；多 profile 按声明顺序合并
```

- 文件**缺失**时：uw-router 首跑扫描 `.fusion/profiles/*/manifest.yaml` 枚举可选项，
  用 AskUserQuestion 询问（"纯软件项目" / 各 profile / 手动配置）并**写入**，此后不再询问
- 文件**存在**时：直接按声明加载，不询问
- 卸载 profile = 从 `active_profiles` 移除该 id；核心文件零残留（合并视图本来就不落盘）

## manifest.yaml schema（逐字段）

```yaml
id: <profile-id>               # 必填。目录名一致，全局唯一
name: <显示名>                  # 必填。人类可读
version: <semver>              # 必填。profile 自身版本
workflow_compat: "<范围>"       # 必填。兼容的 workflow 版本范围；router 加载时校验
                               #   与 WF.md version，不符报错停止（禁止静默忽略）
description: >                 # 必填。一段话说明本 profile 追加的领域行为
  ...

vocabulary:                    # 可选。词表增量（append-only；键为核心词表名）
  <词表名>:                     #   当前核心词表：verify-layer（取值）、module_annotation（模块标注）
    append:
      <取值>: <释义>

state_machine:                 # 可选。状态机增量
  stages:
    S7:
      sequence_append: [<step>]          # 追加于核心 sequence 之后，串行
      artifacts_append:
        <step>: [路径]                   # 该追加步骤的产物
  gates:
    G6.m:
      extra_freeze_condition: <描述>     # 模块级额外冻结条件（满足方可 merge 冻结）
    <新门禁 id>:                          # profile 注册的门禁（如 S7 追加步骤的门禁）
      id: <门禁 id>
      protocol: G-ADV | G-SIGN | G-HUM
      reviewer: <相对 profile 根的 agent 路径>
      signatory: ai | human | ai+human    # G-SIGN 必为 ai+human；G-HUM 必为 human
      target: [<审查对象路径>]

gate_extensions:               # 可选。router 派发该 gate 时内联的 checklist 增量文档
  <G1|G2|G3|G4|G5|G6|G7.regression|G7.report>: docs/gates/<file>.md

stage_extensions:              # 可选。stage 技能开工时读取并同等效力遵循的扩展文档
  <S1|S2|S3|S4|S5|S6|S7|S8>: docs/stages/<file>.md

ask_whitelist_append:          # 可选（2.0）。向核心提问白名单（WF.md decision_layering）
  - <允许提问的领域事项>        #   追加的领域专属条目；合并视图 = 核心五类 + Σ append

assets:                        # 可选。资产清单（相对 profile 根；安装/引用时按此解析）
  agents: [路径]
  scripts: [路径]
  references: [路径]
```

## 合并语义四铁律

1. **append-only**：profile 只能追加（词表取值、序列步骤、门禁、检查维度），**禁止**改写核心既有取值
2. **冲突时 profile 优先**：扩展文档与核心定义冲突时，扩展文档优先（更具体者胜）；多 profile 冲突 → 呈报用户裁决
3. **合并只在上下文，不落盘**：uw-router 构造运行时合并视图（核心词表 + Σ append；S7.sequence + Σ 追加；G6.m 条件 + Σ 增量；核心门禁 + Σ 注册），**绝不写回任何文件**
4. **未激活零影响**：未列于 active_profiles 的 profile，其任何内容（文档/资产/词表）不进入上下文；中途启停 profile 只影响未执行节点，已过门禁不追溯

## 各扩展点的消费时机

| 扩展点 | 消费者 | 时机 |
|--------|--------|------|
| `vocabulary` | 全体（router/stage 技能/reviewer） | 合并视图构造后即生效 |
| `state_machine.stages.S7.sequence_append` / `artifacts_append` | uw-router / uw-verify | S7 调度与执行时 |
| `state_machine.gates.G6.m.extra_freeze_condition` | uw-router / uw-implement / G6.m reviewer | S6 模块循环 merge 前 |
| `state_machine.gates.<新门禁>` | uw-router | 对应阶段节点按协议派发 |
| `gate_extensions.<gate>` | uw-router | 派发该 gate reviewer 时完整内联（行首标注 `[profile <id> 增量]`） |
| `stage_extensions.<stage>` | 对应 stage 技能 | 开工时读取，与 SKILL.md 同等效力 |
| `assets` | 各技能 | 引用时按 manifest 路径解析（安装后为 `.fusion/profiles/<id>/...`） |

## 编写新 profile 指南

1. 复制目录约定建 `<profile-id>/`；`id` 与目录名一致
2. 先梳理领域行为落在哪些扩展点：新词表取值？S7 追加验证步骤？模块级额外冻结条件？新门禁？——能映射到既有扩展点的**禁止**自造机制
3. 长内容一律放 `docs/` 扩展文档，manifest 只留索引与结构化增量；每个扩展文档头部注明：
   > 本文件由 manifest `<扩展点>` 声明引入；与核心定义同等效力，冲突时本文件优先。
4. 扩展文档继承 gates.md 全部总则（上下文隔离 / reviewer 无编辑权 / 对抗立场 / findings 分级）
5. 领域脚本放 `scripts/` 并登记进 `assets`；脚本内的文档引用按安装后路径（`.fusion/profiles/<id>/...`）书写
6. `workflow_compat` 如实填写；workflow 大版本升级时逐点复核扩展点是否仍成立
7. 自测清单：纯软件模式（不激活）零影响；激活后合并视图符合预期；卸载后核心零残留

## 版本兼容

- `workflow_compat` 使用 semver 范围（如 `">=1.0.0 <2.0.0"`）
- uw-router 加载 manifest 时校验：解析失败 / 缺必填字段 / 版本不符 → **明确报错停止**，禁止静默降级或忽略
- workflow 大版本（MAJOR）变更视为扩展点契约可能破坏性变更，所有 profile 须逐点复核
