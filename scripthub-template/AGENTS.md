# ScriptHub（#7，Codex 入口）

本目录是一个**技能载荷模板**（不是安装器、不是项目骨架）：`SKILL.md` 定义了一条轻量脚本开发流水线，
`reference/` 存放协议 guideline 与各类工作流细则，`preference/` 存放用户偏好。

## 硬性规则

1. **不要装给 Codex**：不要把它拷进 `~/.codex/skills` 或 `~/.agents/skills`。
   它是给目标项目/目标平台用的；装进 Codex 会与 SDD 工作流（`#5`/`#6`）的技能互相命中。
2. **不要改规则的位置**：协议只登记在 `SKILL.md` §3 的注册表；细则正文（版本管理、lessonlearnt
   格式、index/readme 写法）只在 `reference/`，用户偏好只在 `preference/`；
   `SKILL.md` §5 是**加载时机的唯一出处**，不重复细则内容。新增协议 = 改 §3 那一行 + 放一个文件。
3. **不要替用户猜协议语法**：`reference/zentgui-action.md` 与 `reference/automated-json-task.md`
   现在是**占位骨架**。在用户填入真实 guideline 之前，遇到这两个协议必须停下来问，禁止推测。
4. **不要给这个模板加安装器**：它是拷贝式载荷，落地方式就是拷 `SKILL.md` + `reference/` + `preference/`。

## 部署到目标项目/平台

```powershell
$tpl = 'D:\01_lixuan\01_AI\00_Project_Template\scripthub-template'
# 例：放到某个平台的技能目录（路径按该平台约定）
Copy-Item "$tpl\SKILL.md"   <平台技能目录>\scripthub\SKILL.md
Copy-Item "$tpl\reference"  <平台技能目录>\scripthub\reference -Recurse
Copy-Item "$tpl\preference" <平台技能目录>\scripthub\preference -Recurse
```

目标项目里**不需要**预建 `scripthub/` 目录——技能首次运行会 bootstrap 空骨架
（`index.md` / `lessonlearnt.md` / `readme/` / `requirement/` / `scripts/` / `lessonlearnt/`）。

## 使用注意

- 触发条件写在 `SKILL.md` 的 frontmatter `description` 里（写小脚本 / 查脚本库 / 沉淀经验 /
  两个私有协议）；驱动流程时以 `SKILL.md` 正文为准，**不要**凭记忆复述七步流程。
- 版本管理**不依赖 git**：绝不调用 git / svn，也不安装任何工具；一切靠文件名与目录名表达版本。
- 验收口径严格按用户措辞（"验收通过" = 最后一版，"v3 验收通过" = 只验收 v3）；
  用户没说验收通过就不要把 `tmp/` 的东西搬进 `scripts/`。

## 关联

- `#5 sdd-workflow-template` / `#6 sdd-workflow-portable-template`：重型 SDD 工作流，
  适合多模块、有接口契约、需要门禁与协作的项目。ScriptHub 超出适用范围时应建议改走它们。
- `#1 circuit-generation-template`：电路领域脚手架，与本技能无重叠。
