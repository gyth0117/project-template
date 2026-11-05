---
title: 在本机（Windows + KiCad 10 + pnpm）验证第三方 KiCad/EDA 项目的测试套件时，先排除四类环境假失败
date: 2026-10-17
category: developer-experience
module: tool-evaluation
problem_type: developer_experience
component: tooling
severity: medium
applies_when:
  - "评估第三方 KiCad / EDA 仓库（候选模板或工具）时，要判断它的离线测试套件是真通过还是本机环境造成的不通过"
  - "在上位机的 Windows 环境复现一个只跑 Linux CI 的项目的等价检查"
  - "准备把“某项目测试不通过/质量不可靠”写进选型结论之前"
retire_when: "本机 Git 默认 autocrlf 行为改变、KiCad 用户配置目录与全局库表机制改变、或 pnpm 不再在 exec/npx 前校验并重装依赖时；检查方式：`git config --get core.autocrlf`、在一次干净配置下直接跑 `kicad-cli sch erc` 看是否仍报 footprint 链接类违规、以及 `pnpm exec node -v` 是否仍触发依赖安装"
tags: [kicad, windows, verification, test-suite, autocrlf, kicad-cli, pnpm, third-party]
---

# 在本机（Windows + KiCad 10 + pnpm）验证第三方 KiCad/EDA 项目的测试套件时，先排除四类环境假失败

## Context

评估一个第三方 KiCad/EDA 项目是否可信时，最硬的证据是在本机把它自己的测试套件跑一遍。但这些项目的 CI 绝大多数只跑 Linux，本机与 CI 的差异会直接变成"失败的测试"，而失败原因与产品质量无关。

触发本条的实测对象：`copperheadhq/copperhead` 0.12.0（TypeScript，KiCad agent CLI）。它自己的 GitHub Actions 工作流只在 `ubuntu-latest` 上运行，且工作流里专门为 Linux runner 手工播种了 KiCad 的全局 footprint 库表——这个前提在本机不存在。

本机环境（本条结论的适用前提）：Windows、KiCad 10.0.4（`kicad-cli` 位于 `C:\Program Files\KiCad\10.0\bin`）、Node 24（Codex 自带运行时，**没有** `npm` / `npx`）、可用的包管理器是 `pnpm`。

同一套件在不同设置下的原始结果：

| 设置 | 结果（共 1200 用例） |
|---|---|
| 直接跑（CRLF 工作区；已播种 KiCad 库表） | 1140 通过 / 39 失败 / 21 跳过（16 个文件失败） |
| 再把工作区转成 LF（autocrlf 仍为 true） | 1140 通过 / 39 失败 / 21 跳过（14 个文件失败） |
| 再叠加临时配置 `autocrlf=false` | 1145 通过 / 34 失败 / 21 跳过（13 个文件失败） |
| 核心子集（5 个文件、90 用例；未播种库表 → 播种后） | 89 通过，唯一失败用例转绿 |

## Guidance

按顺序排除四类环境因素，再去解释剩下的失败。

### 1. KiCad 全局 footprint 库表（最常见的假失败）

ERC 会把"footprint 链接不到库"报成违规，而干净的 KiCad 配置里根本没有全局库表，于是**任何**带 stock footprint 的原理图都会"违规"。

本机实测有效的做法（该配置目录布局不是 KiCad 文档承诺的契约，属实测行为）：把 `KICAD_CONFIG_HOME` 指向一个临时目录，在其中按 KiCad 的 `<主版本>.<次版本>` 子目录写一份 `fp-lib-table`，为 `C:\Program Files\KiCad\10.0\share\kicad\footprints` 下的每个 `.pretty`（本机 155 个）生成一条 `(lib (name …)(type "KiCad")(uri …))` 条目。这样既不污染用户自己的 KiCad 配置，又能让检查在等价条件下跑。KiCad 自带模板 `C:\Program Files\KiCad\10.0\share\kicad\template\fp-lib-table` 用的是 `${KICAD10_FOOTPRINT_DIR}/<name>.pretty` 变量写法，与本机实测的绝对路径写法等效。

验证过的前后对比（同一个 fixture、同一个命令）：

```
未播种: ok=false  erc={"ok":false,"violations":2}  drc={"ok":true,"violations":0}
已播种: ok=true   erc={"ok":true,"violations":0}   drc={"ok":true,"violations":0}   legibility error=0   drift=ok
```

注意一个会误导判断的现象：`kicad-cli` 在受限沙箱里直接跑 `sch erc` 可能报 0 违规，而项目自己的封装在非沙箱下报 2 违规。两者不是同一配置、同一进程环境，**必须先确认两侧用的是同一份 KiCad 用户配置**，否则会把配置差异读成工具差异。

### 2. CRLF / `core.autocrlf`

本机 Git for Windows 的系统配置里 `core.autocrlf=true`，于是 LF 索引在检出时变成 CRLF，而仓库通常没有 `.gitattributes` 兜底。`git ls-files --eol` 会给出 `i/lf w/crlf`。凡是按字节比对快照、或用正则做文本手术的用例都会假失败（断言里两侧文本看起来一模一样）。

做法分两层：

- 把已检出的 tracked 文件统一转成 LF（只影响工作区）；
- 更彻底的一层：用一个临时配置文件设 `[core] autocrlf=false`，并把它通过 `GIT_CONFIG_GLOBAL` 与 `GIT_CONFIG_SYSTEM` 注入被测进程。测试自己 `git init` 出来的临时仓库也会继承该设置，**不需要改用户的全局 Git 配置**。

实测：只做第一层时失败用例数不变（仍是 39，只是失败文件从 16 个降到 14 个），叠加第二层后才降到 34。第二层不可省，因为测试会自己新建仓库。

### 3. `pnpm exec` / `npx` 的依赖校验与重入

以下三条是本机 pnpm 11.25.0 的实测行为（两个错误码都可在 pnpm 源码中搜到，不是文档承诺）：

- `pnpm exec <bin>` 会先校验依赖树，无 TTY 时可能直接以 `ERR_PNPM_ABORTED_REMOVE_MODULES_DIR_NO_TTY` 中止，或在沙箱内因无网络卡住（表现为长时间无输出）；
- 安装结束时 `ERR_PNPM_IGNORED_BUILDS`（如 esbuild 的 postinstall 被拦）会让 `pnpm install` 以退出码 1 结束，看起来像安装失败；
- 本机 Node 运行时没有 `npx`，任何通过 `npx` 启动子进程的用例会直接失败。

做法：设 `CI=true`，并且**直接用 `node node_modules/<pkg>/…` 调入口**跑测试，绕开 `pnpm exec` / `npx` 这一层。

### 4. 沙箱：TS 测试套件的 bundler 需要非沙箱执行

在受限沙箱里，esbuild 启动即报 `Cannot read directory "../../../../../../..": Access is denied`（它沿目录树向上找配置文件时读到盘根），测试根本起不来。这类套件要在非沙箱环境下跑；失败信息形如 "failed to load config"，不要误读成项目配置损坏。

这是本工作区已经出现过的重复模式：此前 `specify check` 同样出现"沙箱内失败、沙箱外通过"，当时的处置就是先在沙箱外复跑再判定（session history）。凡是只在沙箱内观察到的失败（包括库表缺失、CRLF 形态的 diff），都要先带权限复跑一次再写进结论。

### 归因：剩下的失败要按平台分类，不能直接算产品缺陷

排除上述四类后仍失败的用例，本机观察到集中在：POSIX `chmod` 权限语义（`chmod 0o000` 后用"文件不可读"做断言，NTFS 下不成立）、符号链接特权、`npx` 缺失、Windows 路径与换行、以及"逐字节复现"契约。

其中**字节级/契约级**用例（引擎重绘结果与钉住的参考输出逐字节一致、入口函数结果与 CLI JSON 逐字节一致）不能简单归给平台：它们的失败要么是引擎在这套平台上确实产出不同，要么是把换行/路径写进了契约。这一类只有在 Linux 上复跑才能定性。

## Why This Matters

这四类假失败的方向性风险不对称：不排查会把环境差异写成"该项目质量不行"，从而否掉一个本来可用的候选工具；反过来，如果把这些用例一律当成"平台问题"跳过，就可能把真实缺陷也一起放过——尤其是逐字节契约类用例。

代价也可量化：这一轮从"39 个失败"到"能给出可信结论"，中间的诊断（库表、换行、包管理器、沙箱）是主要时间开销，而它们在任何一份项目 README 里都不会写，因为作者的 CI 是 Linux。

## When to Apply

- 评估任何 KiCad / EDA 候选项目，只要本机不是它的 CI 平台；
- 在本机跑第三方 TypeScript/Python 测试套件，尤其是含快照、字节比对、或 `git init` 临时仓库的用例；
- 在写下"某某项目测试不通过"这类结论之前——先确认这一条已经过了一遍。

## Examples

播种 KiCad 全局库表（PowerShell，临时目录，不动用户配置）：

```powershell
$cfg = Join-Path $env:TEMP ('kicadcfg-' + [guid]::NewGuid().ToString('N').Substring(0,8))
$ver = '10.0'
New-Item -ItemType Directory -Path (Join-Path $cfg $ver) -Force | Out-Null
$libs = Get-ChildItem 'C:\Program Files\KiCad\10.0\share\kicad\footprints' -Filter '*.pretty' |
  ForEach-Object { "`t(lib (name `"$($_.BaseName)`")(type `"KiCad`")(uri `"$($_.FullName.Replace('\','/'))`")(options `"`")(descr `"`"))" }
"(fp_lib_table`n`t(version 7)`n" + ($libs -join "`n") + "`n)`n" |
  Set-Content -LiteralPath (Join-Path $cfg "$ver\fp-lib-table") -NoNewline
$env:KICAD_CONFIG_HOME = $cfg
```

关掉 autocrlf 且不改用户全局配置，然后直连 node 跑套件：

```powershell
$g = Join-Path $env:TEMP 'ch-gitconfig'
"[core]`n`tautocrlf = false`n`teol = lf`n" | Set-Content -LiteralPath $g -NoNewline
$env:GIT_CONFIG_GLOBAL = $g
$env:GIT_CONFIG_SYSTEM = $g
$env:CI = 'true'
node node_modules/vitest/vitest.mjs run --reporter=basic
```

注意 `GIT_CONFIG_SYSTEM` 也要设：只设 `GIT_CONFIG_GLOBAL` 时，被测代码新建的仓库仍可能从系统级 Git 配置继承 `autocrlf=true`。

## Related

- 本文实测对象的调研快照：`docs/research/copperhead-project-review.md`（该项目本身与本机实测过程）、`docs/research/ai-eda-agent-landscape.md`（同类项目横向对比）。
- 本仓库的持久经验落位约定：`universal-workflow` 的 S8、`sdd-workflow` / `sdd-workflow-portable` 的 S13 都把经验沉淀产出到目标项目根下的 solutions 目录，`sdd-router` 也写明了产物落位规则——一律落在它自己的 specs 与 solutions 两处，不另起目录。
- `scripthub-template` 的 `lessonlearnt` 两级索引（一行一条索引 + 按编号加载明细）是该技能自带的沉淀机制，而该技能的适用范围是小脚本 / 功能简单的应用，与本条的工程验证场景不同层，需要时交叉引用即可。
