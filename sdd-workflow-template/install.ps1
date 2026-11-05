<#
.SYNOPSIS
    SDD 工作流（#5）安装器 —— 零复制版：只装路由与阶段契约，技能全部来自全局插件。

.DESCRIPTION
    为什么零复制：与上游**一模一样**的技能留在全局插件里就不再复制（零维护、永远跟上游更新）；
    只有"有改动"才需要在项目里放副本，而本工作流目前一个技能都不改——它只用契约层覆盖接缝
    （计划路径、执行模式），所以项目里不需要任何技能副本。

    装什么：
      1. skills/sdd-router/     -> <Target>/.agents/skills/sdd-router/   （路由，唯一入口）
      2. WORKFLOW.md            -> <Target>/.sdd/WORKFLOW.md             （阶段契约，唯一权威）
      3. <Target>/AGENTS.md 追加路由段落（幂等）
      4. specs/ 与 solutions/ 空目录
      5. -SpecKit：跑 specify init 装 .specify/ 骨架，并把 3 个与 superpowers 冲突的
         speckit-* 技能移到 .sdd/disabled-skills/（不在技能根下，不会被加载，可恢复）

    **不复制任何第三方技能**：superpowers / compound-engineering 必须作为全局插件保持启用。

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_proj

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_proj -SpecKit
#>
param(
    [Parameter(Mandatory = $true)][string]$Target,
    [switch]$SpecKit
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot

# 与 superpowers 冲突、必须从项目里移除的 spec-kit 技能（-SpecKit 时自动处理）
$conflictingSpeckitSkills = @('speckit-implement', 'speckit-converge', 'speckit-taskstoissues')

# ---- 目标解析 ----
if (-not (Test-Path -LiteralPath $Target)) { Write-Error "目标路径不存在: $Target" }
$dst       = (Resolve-Path -LiteralPath $Target).Path
$skillsDst = Join-Path $dst '.agents\skills'
$sddDst    = Join-Path $dst '.sdd'

if (-not (Test-Path -LiteralPath (Join-Path $dst '.git'))) {
    Write-Warning "$dst 看起来不是 git 仓库；S6 隔离与 S12 收尾都依赖 git，建议先 git init"
}

# ---- 依赖校验：零复制要求这两个插件在全局启用 ----
$configPath = Join-Path $env:USERPROFILE '.codex\config.toml'
function Test-PluginEnabled {
    param([string]$PluginKey)
    if (-not (Test-Path -LiteralPath $configPath)) { return $true }
    $lines = [IO.File]::ReadAllLines($configPath)
    $header = "[plugins.`"$PluginKey`"]"
    for ($i = 0; $i -lt $lines.Count; $i++) {
        if ($lines[$i].Trim() -eq $header) {
            for ($j = $i + 1; $j -lt $lines.Count; $j++) {
                $t = $lines[$j].Trim()
                if ($t.StartsWith('[')) { return $true }
                if ($t -match '^enabled\s*=\s*(true|false)') { return ($Matches[1] -eq 'true') }
            }
            return $true
        }
    }
    return $true
}

$badPlugins = @()
foreach ($k in 'superpowers@openai-api-curated', 'compound-engineering@compound-engineering-plugin') {
    if (-not (Test-PluginEnabled -PluginKey $k)) { $badPlugins += $k }
}
if ($badPlugins.Count -gt 0) {
    Write-Error ("以下插件在 ~/.codex/config.toml 里被设为 enabled = false，本工作流零复制，依赖它们提供技能:`n  " +
        ($badPlugins -join "`n  ") + "`n请在 Codex 插件页启用它们（或改回 enabled = true）后重跑本安装器。")
}

# ---- 装路由 + 契约 + 目录 ----
New-Item -ItemType Directory -Force $skillsDst, $sddDst | Out-Null

$routerDst = Join-Path $skillsDst 'sdd-router'
if (Test-Path -LiteralPath $routerDst) { Remove-Item -LiteralPath $routerDst -Recurse -Force }
Copy-Item -LiteralPath (Join-Path $src 'skills\sdd-router') -Destination $routerDst -Recurse -Force
Copy-Item -LiteralPath (Join-Path $src 'WORKFLOW.md') -Destination (Join-Path $sddDst 'WORKFLOW.md') -Force
New-Item -ItemType Directory -Force (Join-Path $dst 'specs'), (Join-Path $dst 'solutions') | Out-Null

# ---- 关停清单：从 WORKFLOW.md §3 的 disable-list 注释解析（单一来源，避免两处漂移）----
$workflow = Get-Content (Join-Path $sddDst 'WORKFLOW.md') -Raw
$disableList = @()
if ($workflow -match '(?s)<!--\s*disable-list:\s*(.*?)\s*-->') {
    $disableList = $Matches[1] -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ }
}

# ---- AGENTS.md 路由段落（幂等；.NET 写，无 BOM）----
$agentsFile = Join-Path $dst 'AGENTS.md'
$marker = '<!-- sdd-router:begin -->'
$block = @"

<!-- sdd-router:begin -->
## SDD 工作流（#5）

任何"走 SDD 流程 / 启动工作流 / 继续 / 下一步 / 跳到某阶段 / 看状态"的请求，
先读 ``.sdd/WORKFLOW.md``（阶段契约，唯一权威）与 ``.agents/skills/sdd-router/SKILL.md``，
由 router 判定阶段并调度唯一 owner 技能。禁止绕过 router 直接跑某个阶段，
也不要把某个阶段的技能名凭记忆写出来——去 WORKFLOW.md §1 查。

本工作流**零复制**：技能全部来自全局插件（superpowers / compound-engineering）。
同槽位技能必须在插件 UI 里逐个关闭，清单见 WORKFLOW.md §3。
<!-- sdd-router:end -->
"@
if ((Test-Path -LiteralPath $agentsFile) -and (Select-String -LiteralPath $agentsFile -SimpleMatch $marker -Quiet)) {
    Write-Host '[SDD] AGENTS.md 已含路由段落，跳过'
}
else {
    [IO.File]::AppendAllText($agentsFile, $block, (New-Object Text.UTF8Encoding($false)))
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
    }
    finally { Pop-Location }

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
Write-Host ''
Write-Host '=== SDD 工作流安装完成（零复制） ==='
Write-Host "目标      : $dst"
Write-Host '路由      : .agents/skills/sdd-router/'
Write-Host '阶段契约  : .sdd/WORKFLOW.md'
Write-Host '产物目录  : specs/  solutions/'
if (-not $SpecKit) { Write-Host 'spec-kit  : 未安装（需要时加 -SpecKit）' }
Write-Host ''
if ($disableList.Count -gt 0) {
    Write-Host "还需要你手动做一步 —— 在 Codex 插件 UI 里逐个关掉这 $($disableList.Count) 个技能："
    $disableList | ForEach-Object { Write-Host "    $_" }
    Write-Host '  （为什么关、抢哪个槽，见 .sdd/WORKFLOW.md §3）'
}
else {
    Write-Host '提示：未能从 WORKFLOW.md 解析出关停清单，请手动查看 §3。'
}
Write-Host ''
Write-Host '然后在本项目里说「走 SDD 流程」'
