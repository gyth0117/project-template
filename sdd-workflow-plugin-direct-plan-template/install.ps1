<#
.SYNOPSIS
    SDD 工作流（#11，零复制 · 直出执行计划）安装器。

.DESCRIPTION
    #11 是 #5 的单计划版：superpowers / compound-engineering 继续使用全局插件，不复制技能。
    本安装器只安装 router、阶段契约、冻结工具，以及 spec-kit 项目内的 tasks 覆盖。

    装什么：
      1. skills/sdd-router/                         -> <Target>/.agents/skills/sdd-router/
      2. WORKFLOW.md / THIRD-PARTY-NOTICES.md       -> <Target>/.sdd/
      3. artifacts.yaml + artifact-hash.ps1         -> <Target>/.sdd/
      4. tasks-template.md                          -> <Target>/.specify/templates/overrides/
      5. speckit-tasks/SKILL.md                     -> 覆盖 specify init 生成的项目级技能
      6. <Target>/AGENTS.md                         -> 幂等写入路由段落
      7. specs/ 与 solutions/                       -> 空目录

    前置条件：
      - superpowers 与 compound-engineering 全局插件已安装并启用
      - specify CLI 可用
      - 完整 S1–S12 必须带 -SpecKit

    与 #9 的区别：不复制 vendor 技能；与 #5 的区别：删除 S7 细化，tasks.md 直接作为执行计划。

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_proj -SpecKit
#>
param(
    [Parameter(Mandatory = $true)][string]$Target,
    [switch]$SpecKit
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$conflictingSpeckitSkills = @('speckit-implement', 'speckit-converge', 'speckit-taskstoissues')

# ---- 目标解析 ----
if (-not (Test-Path -LiteralPath $Target)) { Write-Error "目标路径不存在: $Target" }
$dst       = (Resolve-Path -LiteralPath $Target).Path
$skillsDst = Join-Path $dst '.agents\skills'
$sddDst    = Join-Path $dst '.sdd'

if (-not (Test-Path -LiteralPath (Join-Path $dst '.git'))) {
    Write-Warning "$dst 看起来不是 git 仓库；S6 隔离与 S11 收尾都依赖 git，建议先 git init"
}

if (-not $SpecKit) {
    Write-Error '完整 S1–S12 必须使用 -SpecKit；#11 依赖 spec-kit 项目级 .specify/ 骨架'
}

# ---- 零复制依赖校验 ----
$configFile = Join-Path $env:USERPROFILE '.codex\config.toml'
function Get-PluginState {
    param([string]$PluginId)
    if (-not (Test-Path -LiteralPath $configFile)) { return 'no-config' }
    $configText = [IO.File]::ReadAllText($configFile)
    $pattern = '(?ms)^\[plugins\."' + [regex]::Escape($PluginId) + '"\]\s*(.*?)(?=^\[|\z)'
    if ($configText -notmatch $pattern) { return 'not-configured' }
    if ($Matches[1] -match '(?mi)^\s*enabled\s*=\s*false\s*$') { return 'disabled' }
    return 'enabled'
}

$requiredPlugins = @(
    @{
        id   = 'superpowers@openai-api-curated'
        name = 'superpowers'
        path = Join-Path $env:USERPROFILE '.codex\plugins\cache\openai-api-curated\superpowers'
    },
    @{
        id   = 'compound-engineering@compound-engineering-plugin'
        name = 'compound-engineering'
        path = Join-Path $env:USERPROFILE '.codex\plugins\cache\compound-engineering-plugin\compound-engineering'
    }
)

$pluginProblems = @()
foreach ($p in $requiredPlugins) {
    if (-not (Test-Path -LiteralPath $p.path)) {
        $pluginProblems += "$($p.name): 缓存目录不存在 ($($p.path))"
        continue
    }
    $state = Get-PluginState $p.id
    if ($state -ne 'enabled') {
        $pluginProblems += "$($p.name): config.toml 状态为 '$state'，不是 enabled"
    }
}
if ($pluginProblems.Count -gt 0) {
    Write-Error ("#11 是零复制版，以下全局插件依赖未满足：`n  " +
        ($pluginProblems -join "`n  ") + "`n请在 Codex 插件页启用并确认插件已安装后重跑。")
}

if (-not (Get-Command specify -ErrorAction SilentlyContinue)) {
    Write-Error '未找到 specify CLI；先用本库 #4 spec-kit-template 的 install.ps1 装上'
}

# ---- 安装 router、契约、台账、哈希工具 ----
New-Item -ItemType Directory -Force $skillsDst, $sddDst | Out-Null

$routerDst = Join-Path $skillsDst 'sdd-router'
if (Test-Path -LiteralPath $routerDst) { Remove-Item -LiteralPath $routerDst -Recurse -Force }
Copy-Item -LiteralPath (Join-Path $src 'skills\sdd-router') -Destination $routerDst -Recurse -Force

Copy-Item -LiteralPath (Join-Path $src 'WORKFLOW.md') -Destination (Join-Path $sddDst 'WORKFLOW.md') -Force
Copy-Item -LiteralPath (Join-Path $src 'THIRD-PARTY-NOTICES.md') -Destination $sddDst -Force
New-Item -ItemType Directory -Force (Join-Path $dst 'specs'), (Join-Path $dst 'solutions') | Out-Null

$artifactsFile = Join-Path $sddDst 'artifacts.yaml'
if (-not (Test-Path -LiteralPath $artifactsFile)) {
    $skeleton = @'
schema: 1
feature: null
artifacts: {}
history: []
'@
    [IO.File]::WriteAllText($artifactsFile, $skeleton, (New-Object Text.UTF8Encoding($false)))
    Write-Host "[SDD] 已创建批准台账: $artifactsFile"
}

$scriptsDst = Join-Path $sddDst 'scripts'
New-Item -ItemType Directory -Force $scriptsDst | Out-Null
Copy-Item -LiteralPath (Join-Path $src 'scripts\artifact-hash.ps1') -Destination $scriptsDst -Force

# ---- spec-kit 骨架 + #11 项目级 tasks 覆盖 ----
Push-Location $dst
try {
    specify init --here --force --non-interactive --integration codex --integration-options="--skills"
    if ($LASTEXITCODE -ne 0) {
        throw "specify init 失败（退出码 $LASTEXITCODE）；修复 spec-kit CLI 后重跑"
    }
}
finally { Pop-Location }

$overrideDir = Join-Path $dst '.specify\templates\overrides'
New-Item -ItemType Directory -Force $overrideDir | Out-Null
Copy-Item -LiteralPath (Join-Path $src 'templates\tasks-template.md') `
    -Destination (Join-Path $overrideDir 'tasks-template.md') -Force

$tasksSkillDst = Join-Path $skillsDst 'speckit-tasks'
if (-not (Test-Path -LiteralPath $tasksSkillDst)) {
    Write-Error '-SpecKit 安装后未找到 speckit-tasks，无法应用 plan-block 覆盖'
}
Copy-Item -LiteralPath (Join-Path $src 'skills\speckit-tasks\SKILL.md') `
    -Destination (Join-Path $tasksSkillDst 'SKILL.md') -Force

$disabledDir = Join-Path $sddDst 'disabled-skills'
$moved = @()
foreach ($n in $conflictingSpeckitSkills) {
    $p = Join-Path $skillsDst $n
    if (Test-Path -LiteralPath $p) {
        New-Item -ItemType Directory -Force $disabledDir | Out-Null
        Move-Item -LiteralPath $p -Destination $disabledDir -Force
        $moved += $n
    }
}
if ($moved.Count -gt 0) {
    Write-Host "[SDD] 已移出冲突技能（可恢复；不在技能根下，不会被加载）: $($moved -join ', ')"
    Write-Host "      位置: $disabledDir"
}

# ---- 关停清单（从 WORKFLOW.md §3 注释解析，单一来源）----
$workflow = Get-Content (Join-Path $sddDst 'WORKFLOW.md') -Raw
$disableList = @()
if ($workflow -match '(?s)<!--\s*disable-list:\s*(.*?)\s*-->') {
    $disableList = $Matches[1] -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ }
}

# ---- AGENTS.md 路由段落（幂等；单引号 here-string 保留 Markdown 反引号）----
$agentsFile = Join-Path $dst 'AGENTS.md'
$block = @'

<!-- sdd-router:begin -->
## SDD 工作流（#11 零复制 · 直出执行计划）

任何"走 SDD 流程 / 启动工作流 / 继续 / 下一步 / 跳到某阶段 / 看状态"的请求，
先读 `.sdd/WORKFLOW.md`（阶段契约，唯一权威）与 `.agents/skills/sdd-router/SKILL.md`，
由 router 判定阶段并调度唯一 owner 技能。禁止绕过 router 直接跑某个阶段。

#11 是零复制版：superpowers / compound-engineering 来自全局插件，必须保持启用。
冲突技能按 WORKFLOW.md §3.1 在插件 UI 里逐个关闭；不要复制这些插件技能到项目里。
完整 S1–S12 必须存在 `.specify/`，否则 router 不得启动。
**S5 的 `tasks.md` 就是唯一执行计划**；禁止创建 `exec-plan.md` 或第二份计划。
`### Task` 块必须从 Task 1 到文件末尾连续排列，`##` 标题只能放在任务列表之前。
S1–S5 每阶段先跑 `ce-doc-review`（≤3 轮）再进人工门禁：P1=S1、P2=S2、P3=S3、P4=S5，
S4 无人工门禁；审查 pass 后按 `.sdd/artifacts.yaml` 冻结。
<!-- sdd-router:end -->
'@
if (Test-Path -LiteralPath $agentsFile) {
    $agentsText = [IO.File]::ReadAllText($agentsFile)
    $pattern = '(?s)<!-- sdd-router:begin -->.*?<!-- sdd-router:end -->'
    if ($agentsText -match $pattern) {
        $updated = [regex]::Replace($agentsText, $pattern, $block.Trim())
        [IO.File]::WriteAllText($agentsFile, $updated, (New-Object Text.UTF8Encoding($false)))
        Write-Host "[SDD] 已更新路由段落: $agentsFile"
    }
    else {
        [IO.File]::AppendAllText($agentsFile, $block, (New-Object Text.UTF8Encoding($false)))
        Write-Host "[SDD] 已写入路由段落: $agentsFile"
    }
}
else {
    [IO.File]::WriteAllText($agentsFile, $block.Trim(), (New-Object Text.UTF8Encoding($false)))
    Write-Host "[SDD] 已写入路由段落: $agentsFile"
}

# ---- 摘要 ----
$installed = @(Get-ChildItem $skillsDst -Directory).Count
Write-Host ''
Write-Host '=== SDD 工作流（#11 零复制 · 直出执行计划）安装完成 ==='
Write-Host "目标      : $dst"
Write-Host "技能      : 本次新增 sdd-router 与 speckit-tasks 覆盖，当前 .agents/skills/ 共 $installed 个"
Write-Host '全局插件  : superpowers + compound-engineering（不在项目内复制）'
Write-Host '阶段契约  : .sdd/WORKFLOW.md'
Write-Host '批准台账  : .sdd/artifacts.yaml'
Write-Host '计划      : S5 的 tasks.md 即执行计划（无 S7 细化 / 无 exec-plan.md；原 S8 执行 = S7）'
Write-Host '产物目录  : specs/  solutions/'
Write-Host ''
if ($disableList.Count -gt 0) {
    Write-Host "还需要你在插件 UI 里逐个关闭这 $($disableList.Count) 个同槽位技能："
    $disableList | ForEach-Object { Write-Host "    $_" }
    Write-Host '  （原因与槽位见 .sdd/WORKFLOW.md §3.1）'
}
else {
    Write-Host '提示：未能从 WORKFLOW.md 解析出关停清单，请手动查看 §3.1。'
}
Write-Host ''
Write-Host '然后在本项目里说「走 SDD 流程」'
