<#
.SYNOPSIS
    SDD 工作流（#9，自带技能 · 直出执行计划）安装器：把 vendor/ 里的技能装进目标项目，可在没装插件的机器上直接用。

.DESCRIPTION
    与 #6 的区别：**删掉 S7「细化」，原 S8 执行重编号为 S7**。S5 的 tasks.md 直接就是执行计划，
    不再产生 exec-plan.md；S1–S5 每阶段加 ce-doc-review（≤3 轮）与 .sdd/artifacts.yaml 冻结台账。
    **完整 S1–S12 流程必须加 -SpecKit**；不带时只安装 superpowers / CE 技能副本，不能启动 SDD 阶段。

    装什么：
      1. vendor/superpowers/skills/*            (12 个) -> <Target>/.agents/skills/
         vendor/compound-engineering/skills/*   (14 个) -> <Target>/.agents/skills/
      2. skills/sdd-router/                              -> <Target>/.agents/skills/sdd-router/
      3. WORKFLOW.md / THIRD-PARTY-NOTICES.md            -> <Target>/.sdd/
      4. artifacts.yaml + scripts/artifact-hash.ps1       -> <Target>/.sdd/
      5. <Target>/AGENTS.md 追加路由段落（幂等）
      6. specs/ 与 solutions/ 空目录
      7. -SpecKit：跑 specify init 装 .specify/ 骨架；再用本模板覆盖 speckit-tasks 技能与
         tasks-template（plan-block 格式），并把 3 个与 superpowers 冲突的 speckit-* 技能
         移到 .sdd/disabled-skills/（不在技能根下，不会被加载，可恢复）

    冲突处理：本版自带技能，若**该机器启用了** superpowers / compound-engineering 中任一插件，
    会出现两份同名技能，需按 WORKFLOW.md §3.1 在插件 UI 里逐个关掉（安装器会检测并提醒）。

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_proj

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_proj -SpecKit
#>
param(
    [Parameter(Mandatory = $true)][string]$Target,
    [switch]$SpecKit,
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot

$bundles = @(
    @{ name = 'superpowers';          path = Join-Path $src 'vendor\superpowers\skills' },
    @{ name = 'compound-engineering'; path = Join-Path $src 'vendor\compound-engineering\skills' }
)
$conflictingSpeckitSkills = @('speckit-implement', 'speckit-converge', 'speckit-taskstoissues')

# ---- 目标解析 ----
if (-not (Test-Path -LiteralPath $Target)) { Write-Error "目标路径不存在: $Target" }
$dst       = (Resolve-Path -LiteralPath $Target).Path
$skillsDst = Join-Path $dst '.agents\skills'
$sddDst    = Join-Path $dst '.sdd'

if (-not (Test-Path -LiteralPath (Join-Path $dst '.git'))) {
    Write-Warning "$dst 看起来不是 git 仓库；S6 隔离与 S11 收尾都依赖 git，建议先 git init"
}

# ---- 自带技能完整性检查 ----
foreach ($b in $bundles) {
    if (-not (Test-Path -LiteralPath $b.path)) {
        Write-Error "缺少自带技能目录（模板不完整）: $($b.path)"
    }
}

# ---- 复制技能 ----
New-Item -ItemType Directory -Force $skillsDst, $sddDst | Out-Null

$copied = 0
$skipped = @()
foreach ($b in $bundles) {
    foreach ($d in Get-ChildItem $b.path -Directory) {
        $to = Join-Path $skillsDst $d.Name
        if ((Test-Path -LiteralPath $to) -and -not $Force) {
            $skipped += $d.Name
            continue
        }
        if (Test-Path -LiteralPath $to) { Remove-Item -LiteralPath $to -Recurse -Force }
        Copy-Item -LiteralPath $d.FullName -Destination $to -Recurse -Force
        $copied++
    }
}
if ($skipped.Count -gt 0) {
    Write-Warning "已存在、跳过（加 -Force 覆盖）: $($skipped -join ', ')"
}

$routerDst = Join-Path $skillsDst 'sdd-router'
if (Test-Path -LiteralPath $routerDst) { Remove-Item -LiteralPath $routerDst -Recurse -Force }
Copy-Item -LiteralPath (Join-Path $src 'skills\sdd-router') -Destination $routerDst -Recurse -Force

Copy-Item -LiteralPath (Join-Path $src 'WORKFLOW.md') -Destination (Join-Path $sddDst 'WORKFLOW.md') -Force
Copy-Item -LiteralPath (Join-Path $src 'THIRD-PARTY-NOTICES.md') -Destination $sddDst -Force
New-Item -ItemType Directory -Force (Join-Path $dst 'specs'), (Join-Path $dst 'solutions') | Out-Null

$artifactsFile = Join-Path $sddDst 'artifacts.yaml'
if (-not (Test-Path -LiteralPath $artifactsFile)) {
    $skeleton = @"
schema: 1
feature: null
artifacts: {}
history: []
"@
    [IO.File]::WriteAllText($artifactsFile, $skeleton, (New-Object Text.UTF8Encoding($false)))
    Write-Host "[SDD] 已创建批准台账: $artifactsFile"
}

$scriptsDst = Join-Path $sddDst 'scripts'
New-Item -ItemType Directory -Force $scriptsDst | Out-Null
Copy-Item -LiteralPath (Join-Path $src 'scripts\artifact-hash.ps1') -Destination $scriptsDst -Force

# ---- 关停清单（从 WORKFLOW.md §3 注释解析，单一来源）----
$workflow = Get-Content (Join-Path $sddDst 'WORKFLOW.md') -Raw
$disableList = @()
if ($workflow -match '(?s)<!--\s*disable-list:\s*(.*?)\s*-->') {
    $disableList = $Matches[1] -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ }
}
function Get-PluginState {
    param([string]$PluginId)
    $configFile = Join-Path $env:USERPROFILE '.codex\config.toml'
    if (-not (Test-Path -LiteralPath $configFile)) { return 'unknown' }
    $configText = [IO.File]::ReadAllText($configFile)
    $pattern = '(?ms)^\[plugins\."' + [regex]::Escape($PluginId) + '"\]\s*(.*?)(?=^\[|\z)'
    if ($configText -notmatch $pattern) { return 'unknown' }
    if ($Matches[1] -match '(?mi)^\s*enabled\s*=\s*false\s*$') { return 'disabled' }
    return 'enabled'
}

$superpowersCached = Test-Path -LiteralPath (Join-Path $env:USERPROFILE '.codex\plugins\cache\openai-api-curated\superpowers')
$ceCached = Test-Path -LiteralPath (Join-Path $env:USERPROFILE '.codex\plugins\cache\compound-engineering-plugin\compound-engineering')
$superpowersState = Get-PluginState 'superpowers@openai-api-curated'
$ceState = Get-PluginState 'compound-engineering@compound-engineering-plugin'
$superpowersPresent = $superpowersCached -and $superpowersState -ne 'disabled'
$cePresent = $ceCached -and $ceState -ne 'disabled'
$pluginsPresent = $superpowersPresent -or $cePresent

# ---- AGENTS.md 路由段落（幂等；.NET 写，无 BOM）----
$agentsFile = Join-Path $dst 'AGENTS.md'
$marker = '<!-- sdd-router:begin -->'
$block = @"

<!-- sdd-router:begin -->
## SDD 工作流（#9 自带技能 · 直出执行计划）

任何"走 SDD 流程 / 启动工作流 / 继续 / 下一步 / 跳到某阶段 / 看状态"的请求，
先读 ``.sdd/WORKFLOW.md``（阶段契约，唯一权威）与 ``.agents/skills/sdd-router/SKILL.md``，
由 router 判定阶段并调度唯一 owner 技能。禁止绕过 router 直接跑某个阶段，
也不要把某个阶段的技能名凭记忆写出来——去 WORKFLOW.md §1 查。

本项目技能是**装的副本**（自带，不依赖全局插件）：superpowers 12 + CE 14 + sdd-router。
完整 S1–S12 要求安装时使用 ``-SpecKit``；未带该参数时不要启动 SDD 阶段。
若这台机器启用了任一对应插件，同名技能会出现两份，按 WORKFLOW.md §3.1 在插件 UI 里关掉。
**S5 的 ``tasks.md`` 就是执行计划**（``### Task N`` 块）；禁止创建 ``exec-plan.md`` 或第二份计划。
S1–S5 每阶段先跑 ``ce-doc-review``（≤3 轮）再进人工门禁：P1=S1、P2=S2、P3=S3、P4=S5，S4 无人工门禁。
审查 pass 后按 ``.sdd/artifacts.yaml`` 冻结；冻结产物被改动时 router 必须停下。
<!-- sdd-router:end -->
"@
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

# ---- 可选：spec-kit 骨架 + 移出冲突技能 ----
if ($SpecKit) {
    if (-not (Get-Command specify -ErrorAction SilentlyContinue)) {
        Write-Error '未找到 specify CLI；先用本库 #4 spec-kit-template 的 install.ps1 装上，再加 -SpecKit'
    }
    Push-Location $dst
    try {
        specify init --here --force --non-interactive --integration codex --integration-options="--skills"
        if ($LASTEXITCODE -ne 0) {
            throw "specify init 失败（退出码 $LASTEXITCODE）；修复 spec-kit CLI 后重跑 -SpecKit"
        }
    }
    finally { Pop-Location }

    # #9：覆盖 spec-kit 的 tasks 产出契约，让 tasks.md 直接就是执行计划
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
    Write-Host '[SDD] 已覆盖 speckit-tasks 与 tasks-template（tasks.md 直接产出执行计划）'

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
}

# ---- 摘要 ----
$installed = @(Get-ChildItem $skillsDst -Directory).Count
Write-Host ''
Write-Host '=== SDD 工作流（#9 自带技能 · 直出执行计划）安装完成 ==='
Write-Host "目标      : $dst"
Write-Host "技能      : 本次复制 $copied 个 + sdd-router，当前 .agents/skills/ 共 $installed 个"
Write-Host '阶段契约  : .sdd/WORKFLOW.md'
Write-Host '批准台账  : .sdd/artifacts.yaml'
Write-Host '计划      : S5 的 tasks.md 即执行计划（无 S7 细化 / 无 exec-plan.md；原 S8 执行 = S7）'
Write-Host '产物目录  : specs/  solutions/'
if (-not $SpecKit) { Write-Host 'spec-kit  : 未安装；仅技能副本可用，完整 S1–S12 必须重跑并加 -SpecKit' }
Write-Host ''
if ($pluginsPresent) {
    $which = @()
    if ($superpowersPresent) { $which += 'superpowers' }
    if ($cePresent) { $which += 'compound-engineering' }
    Write-Host "注意：本机检测到已启用的 $($which -join ' / ') 插件缓存，本版自带同名技能，会有两份。"
    if ($disableList.Count -gt 0) {
        Write-Host "请在插件 UI 里按 §3.1 逐个关掉下面这些（只关你实际启用的插件对应的项）："
        $disableList | ForEach-Object { Write-Host "    $_" }
    }
    Write-Host '  或者干脆整插件关掉（本机已有项目级副本，不会缺技能）。'
}
else {
    Write-Host '未检测到已启用的对应插件缓存，无需处理冲突——自带技能已够用。'
}
Write-Host ''
Write-Host '然后在本项目里说「走 SDD 流程」'
