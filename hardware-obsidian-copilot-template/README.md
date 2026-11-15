# Hardware Obsidian Copilot Template

> 硬件项目 Obsidian Vault 的轻量 AI 工作区模板。
>
> 它不创建或重排现有 `00`～`09` 业务文件夹，只向项目根目录增加：
> `Project.md`、`10_Notes/`、GitHub Copilot 指令与 Agent Skills，以及本地 Git
> 每日维护脚本。

## 1. 定位

本模板适合一个“整个硬件项目文件夹就是 Obsidian Vault，同时也是 GitHub
Copilot workspace”的项目。

它解决的问题：

- 允许随时记录流水账，不要求复杂模板；
- 把原始记录、AI 草稿、待确认内容和低价值归档统一放入 `10_Notes/`；
- 让高价值内容在成熟后进入已有 `00`～`09` 业务文件夹；
- 用根目录 `Project.md` 作为项目 Vault 的索引，AI 先读它再决定搜索哪些目录；
- 通过 GitHub Copilot 的仓库级和路径级指令，约束 AI 的读取、写入、
  来源标注和交付行为；
- 提供格式整理、项目问答和“地道英文基础上直译”三个项目级 skills；
- 用本地 Git 管理 Markdown，并可注册每日维护任务；
- 为未来 PI、项目看板和 Agent 联动保留文件级接缝，但不要求现在强耦合。

不包含：

- 不创建 `00`～`09` 业务文件夹；
- 不移动、重命名或改写已有业务资料；
- 不安装 Obsidian 插件；
- 不生成项目看板或 PI dashboard；
- 不要求 AI 能解析所有 PDF、原理图、PCB 和测试数据。

## 2. 部署后的目录

```text
<硬件项目根目录>/
├── Project.md                      # 项目 Vault 索引；不由 00_imformation 管理
├── 00_imformation/                 # 原有，保持不变
├── 01_Schematics/                  # 原有，保持不变
├── ...
├── 09_Certification/               # 原有，保持不变
├── 10_Notes/                       # 本模板新增
│   ├── README.md
│   ├── inbox/
│   ├── drafts/
│   ├── review/
│   ├── archive/
│   ├── maintenance/
│   ├── templates/
│   └── tools/
├── .gitignore                      # Markdown-only 本地 Git 规则（安装器维护段）
└── .github/
    ├── copilot-instructions.md
    ├── instructions/
        ├── capture-workspace.instructions.md
        └── project-notes.instructions.md
    └── skills/
        ├── format-notes/SKILL.md
        ├── project-question/SKILL.md
        ├── literal-translation/SKILL.md
        └── daily-note-maintenance/SKILL.md
```

`10_Notes/` 是工作台，不是项目知识的最终主库。上下文完整、价值高、AI 不容
易误解的内容，最终应进入 `00`～`09`。

## 3. GitHub Copilot 指令格式

模板使用三类官方 Copilot 定制文件：

1. `.github/copilot-instructions.md`：仓库级指令，适用于整个 workspace；
2. `.github/instructions/*.instructions.md`：路径级指令，通过 frontmatter
   的 `applyTo` glob 指定适用文件。
3. `.github/skills/<name>/SKILL.md`：项目级 Agent Skills，通过 frontmatter
   `name` 和 `description` 声明用途。

`[事实]` 该结构依据 GitHub 官方仓库自定义指令文档：
<https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions>。
项目级 skills 的 `.github/skills/<name>/SKILL.md` 格式依据：
<https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills>。
不同 Copilot 界面版本对路径级指令的支持范围可能不同；仓库级
`copilot-instructions.md` 是必须始终保留的基线，路径级文件用于支持它的界面。

本模板提供：

- `format-notes`：只整理格式，不改技术含义；
- `project-question`：先读 `Project.md`，再按问题路由查项目笔记；
- `literal-translation`：中译英以地道英文表达为基础直译，不逐字硬译、不意译增删；
- `daily-note-maintenance`：仅供每日定时任务调用的增量维护流程；
- `capture-workspace.instructions.md`：约束 `10_Notes/**/*.md`，把它们当作
  低上下文原始记录和 AI 草稿，不作为项目事实；
- `project-notes.instructions.md`：约束 `00`～`09` 下的 Markdown，把它们当作
  高价值项目知识与证据。

仓库级指令保持短小，详细规则放在路径级文件中，避免 Copilot 上下文膨胀。

## 4. 部署到已有硬件项目

目标项目必须已经存在。安装器不会创建 `00`～`09`。

```powershell
D:\01_lixuan\01_AI\00_Project_Template\hardware-obsidian-copilot-template\install.ps1 `
  -Target D:\projects\my_hardware_project `
  -SetupGit `
  -RegisterDailyTask `
  -DailyAt 03:00
```

安装器行为：

- 创建缺失的 `10_Notes/` 目录；
- 创建根目录 `Project.md`（若已存在则永不覆盖）；
- 复制 `10_Notes/README.md` 和 `templates/` 中的模板；
- 复制每日维护脚本和 maintenance 目录；
- 已存在的同名文件默认跳过；
- 如果目标已有 `.github/copilot-instructions.md`，追加
  `<!-- hardware-obsidian-copilot:begin -->` 管理段，不覆盖用户原有内容；
- 复制两个路径级 Copilot 指令文件和四个项目级 skills；
- `-SetupGit`：初始化本地 Git（若需要）并合并 Markdown-only `.gitignore`；
- `-RegisterDailyTask`：注册每天运行的 Windows 计划任务；
- 不触碰 `00`～`09` 中的任何文件。

需要覆盖模板自身文件时：

```powershell
.\install.ps1 -Target D:\projects\my_hardware_project -Force
```

`-Force` 会覆盖 `10_Notes/templates/`、`10_Notes/tools/`、Copilot skills 和
路径级指令中的同名模板文件；仓库级 `copilot-instructions.md` 仍只替换受
marker 管理的内容，`Project.md` 始终保留用户版本。

## 5. 使用流程

### 5.1 随手记录

在 `10_Notes/inbox/` 中记录，不要求先分类和补全属性。

```markdown
# 2026-11-15

- 看保护电路，觉得 24V 阈值可能有问题。
- R12/R13 分压比需要重新算。
- 明天确认 TVS 钳位电压。
```

### 5.2 只整理格式

调用 `format-notes` skill：

```text
使用 format-notes 整理 10_Notes/inbox/2026-11-15.md。
输出到 10_Notes/drafts，只改格式，不改技术含义，不补充事实。
```

### 5.3 升级为项目上下文

当碎片出现明确对象、背景、依据、结论和未知项后，用
`10_Notes/templates/context-candidate.md` 整理候选笔记。

用户确认后，把候选笔记放入 `00`～`09` 中最合适的业务目录，例如：

- 项目背景、竞品、需求、标准 → `00_imformation/`
- 原理图分析、review、changelist → `01_Schematics/`
- PCB 设计和 review → `02_PCB/`
- BOM 和替代料分析 → `03_BOM/`
- 软件版本和升级记录 → `04_Software/`
- 测试方案、结果和工厂测试 → `05_Test/`
- 计算、推导和仿真 → `06_CAL_SIM/`
- milestone 交付文档和 PI planning → `07_Document/`
- datasheet 阅读和器件选型 → `08_Component/`
- 认证要求和 review → `09_Certification/`

### 5.4 生成交付草稿

Copilot 基于已确认的项目笔记生成 `10_Notes/drafts/` 中的草稿。正文中的 AI
内容使用可见 callout 标记：

```markdown
> [!ai-generated] AI 整理
> 此段由 AI 改写，来源：[[Some Project Note]]。

> [!ai-derived] AI 推导
> 此推导尚未完成用户确认。

> [!needs-confirmation] 待确认
> 当前资料不足以确定该参数。
```

草稿经过用户检查后，才能进入 `07_Document/` 或作为正式交付内容使用。

### 5.5 回答项目问题

调用 `project-question` skill。它先读根目录的 `Project.md`，然后根据问题路由
决定搜索哪些业务目录。

Copilot 的上下文优先级：

1. 根目录 `Project.md` 中的项目索引、目录路由和问题路由；
2. 与问题相关的 `00`～`09` 项目笔记；
3. `10_Notes/drafts/` 中的 AI 草稿，仅作为待审核内容；
4. `10_Notes/inbox/` 和 `archive/` 只允许格式整理，不作为项目事实。

### 5.6 直译成英文

调用 `literal-translation` skill：

```text
使用 literal-translation 把 10_Notes/inbox/2026-11-15.md 直译成英文。
使用自然地道的英文表达，但保持信息、逻辑、限定词、不确定性和技术术语不增删。
```

## 6. 本地 Git 与每日维护

`-SetupGit` 会初始化本地 Git（若目标还不是仓库），并把 `.gitignore` 配置成
跟踪 Markdown、`.gitignore`、Copilot 配置和 `10_Notes/tools/`。硬件工程
二进制文件不会进入本地知识历史。

每日任务默认调用：

```powershell
10_Notes\tools\daily-maintenance.ps1 `
  -Vault <VaultRoot> `
  -RunCopilot `
  -Commit
```

任务执行流程：

1. 找出最近 24 小时修改或新增的 Markdown；
2. 在 `10_Notes/maintenance/runs/` 生成本次维护任务；
3. 调用 GitHub Copilot CLI，并显式读取 `daily-note-maintenance` skill；
4. 只填充缺失的安全字段，添加少量有依据的关键词和双链；
5. 更新 `Project.md` 的“最近维护索引”；
6. 更新 `10_Notes/maintenance/index.md`；
7. 只把 Markdown 变更提交到本地 Git。

默认不会把笔记自动移动到 `00`～`09`，只写入 `hw_suggested_folder` 供你确认。
如需手动运行一次：

```powershell
10_Notes\tools\daily-maintenance.ps1 -Vault <VaultRoot> -RunCopilot -Commit
```

定时任务依赖已安装并登录的 GitHub Copilot CLI。没有 CLI 时，`install.ps1`
仍可安装 Agent 工作区，但会拒绝注册每日任务。

## 7. 与未来插件的关系

本模板只提供文件级基础，不调用 PI plan、项目看板或其他插件的内部 API。

未来可组合的部分：

- story 与 `10_Notes/` 或业务项目笔记建立 wikilink；
- 项目看板读取 `00`～`09` 中的高价值笔记；
- 看板创建的草稿先进入 `10_Notes/`，确认后再升级；
- Agent 生成内容继续保留来源、AI 标记和审核状态。

插件不需要复制本模板的内部格式，只需保留未知 frontmatter 和 Markdown
wikilink。未来通过 adapter 建立最小整合。

## 8. 依赖

- Windows PowerShell 7 或 Windows PowerShell 5.1；
- Obsidian；
- GitHub Copilot workspace；
- GitHub Copilot CLI（仅每日自动维护需要）；
- 无 Python、Node.js 或第三方插件依赖。

## 9. 模板结构

```text
hardware-obsidian-copilot-template/
├── README.md
├── install.ps1
└── payload/
    ├── .github/
    │   ├── copilot-instructions.md
    │   ├── instructions/
    │   │   ├── capture-workspace.instructions.md
    │   │   └── project-notes.instructions.md
    │   └── skills/
    │       ├── format-notes/SKILL.md
    │       ├── project-question/SKILL.md
    │       ├── literal-translation/SKILL.md
    │       └── daily-note-maintenance/SKILL.md
    ├── Project.md
    ├── .gitignore
    └── 10_Notes/
        ├── README.md
        ├── inbox/
        ├── drafts/
        ├── review/
        ├── archive/
        ├── maintenance/
        │   ├── README.md
        │   ├── index.md
        │   └── runs/
        ├── templates/
            ├── raw-capture.md
            ├── context-candidate.md
            └── deliverable-draft.md
        └── tools/
            ├── README.md
            └── daily-maintenance.ps1
```

## 10. 验证

```powershell
# 在临时目录验证安装器
$tmp = Join-Path $env:TEMP ('hw-obsidian-' + [guid]::NewGuid())
New-Item -ItemType Directory $tmp | Out-Null
.\install.ps1 -Target $tmp
Test-Path (Join-Path $tmp '10_Notes\README.md')
Test-Path (Join-Path $tmp 'Project.md')
Test-Path (Join-Path $tmp '.github\copilot-instructions.md')
Get-ChildItem (Join-Path $tmp '.github\instructions')
Get-ChildItem (Join-Path $tmp '.github\skills')
```

安装器应输出新增和跳过文件清单，并明确说明未触碰 `00`～`09`。
