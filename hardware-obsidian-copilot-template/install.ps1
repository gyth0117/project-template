<#
.SYNOPSIS
    硬件项目 Obsidian + GitHub Copilot 工作区安装器。

.DESCRIPTION
    只向已有硬件项目根目录增加：
      Project.md                              -> <Target>/Project.md（不存在时）
      10_Notes/                               -> <Target>/10_Notes/
      .github/instructions/*.instructions.md  -> <Target>/.github/instructions/
      .github/skills/*/SKILL.md               -> <Target>/.github/skills/
      repository-wide Copilot section         -> <Target>/.github/copilot-instructions.md

    不创建、移动或修改 00～09 业务文件夹。

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_hardware_project

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_hardware_project -Force

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_hardware_project -SetupGit

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_hardware_project -SetupGit -RegisterDailyTask -DailyAt 03:00
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$Target,

    # 覆盖模板管理的 10_Notes 文件和路径级指令；仓库级 Copilot 指令只替换 marker 段。
    [switch]$Force,

    # 初始化本地 Git（若需要）并合并 Markdown-only .gitignore 规则。
    [switch]$SetupGit,

    # 注册每天运行一次的 Windows 计划任务。需要已安装并登录 GitHub Copilot CLI。
    [switch]$RegisterDailyTask,

    [ValidatePattern('^\d{2}:\d{2}$')]
    [string]$DailyAt = '03:00',

    [string]$TaskName = ''
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$payload = Join-Path $src 'payload'
$notesSrc = Join-Path $payload '10_Notes'
$githubSrc = Join-Path $payload '.github'
$projectSource = Join-Path $payload 'Project.md'
$gitignoreSource = Join-Path $payload '.gitignore'

if (-not (Test-Path -LiteralPath $Target)) {
    throw "目标路径不存在: $Target"
}

$dst = (Resolve-Path -LiteralPath $Target).Path
$notesDst = Join-Path $dst '10_Notes'
$githubDst = Join-Path $dst '.github'
$instructionsDst = Join-Path $githubDst 'instructions'
$skillsDst = Join-Path $githubDst 'skills'

$expectedBusinessDirs = @(
    '00_imformation',
    '01_Schematics',
    '02_PCB',
    '03_BOM',
    '04_Software',
    '05_Test',
    '06_CAL_SIM',
    '07_Document',
    '08_Component',
    '09_Certification'
)

$missingBusinessDirs = @(
    $expectedBusinessDirs | Where-Object {
        -not (Test-Path -LiteralPath (Join-Path $dst $_))
    }
)

if ($missingBusinessDirs.Count -gt 0) {
    Write-Warning (
        "目标目录缺少预期业务文件夹: $($missingBusinessDirs -join ', ')。" +
        "安装器不会创建或修改这些目录，将继续只安装 AI 工作区。"
    )
}

New-Item -ItemType Directory -Force $notesDst, $instructionsDst, $skillsDst | Out-Null

$copied = [System.Collections.Generic.List[string]]::new()
$skipped = [System.Collections.Generic.List[string]]::new()

function Copy-TemplateFiles {
    param(
        [Parameter(Mandatory = $true)][string]$SourceRoot,
        [Parameter(Mandatory = $true)][string]$DestinationRoot
    )

    Get-ChildItem -LiteralPath $SourceRoot -File -Recurse | ForEach-Object {
        $relative = $_.FullName.Substring($SourceRoot.Length).TrimStart('\', '/')
        $destination = Join-Path $DestinationRoot $relative
        $destinationDir = Split-Path -Parent $destination
        New-Item -ItemType Directory -Force $destinationDir | Out-Null

        if ((Test-Path -LiteralPath $destination) -and -not $Force) {
            $skipped.Add($destination)
            return
        }

        Copy-Item -LiteralPath $_.FullName -Destination $destination -Force
        $copied.Add($destination)
    }
}

Copy-TemplateFiles -SourceRoot $notesSrc -DestinationRoot $notesDst
Copy-TemplateFiles -SourceRoot (Join-Path $githubSrc 'instructions') -DestinationRoot $instructionsDst
Copy-TemplateFiles -SourceRoot (Join-Path $githubSrc 'skills') -DestinationRoot $skillsDst

# Project.md is the user-owned project index. Never overwrite an existing file,
# even with -Force.
$targetProject = Join-Path $dst 'Project.md'
if (Test-Path -LiteralPath $targetProject) {
    $skipped.Add($targetProject)
}
else {
    Copy-Item -LiteralPath $projectSource -Destination $targetProject
    $copied.Add($targetProject)
}

# 仓库级 Copilot 指令：保留用户已有内容，只维护 marker 段。
$sourceWide = Join-Path $githubSrc 'copilot-instructions.md'
$targetWide = Join-Path $githubDst 'copilot-instructions.md'
$wideContent = [IO.File]::ReadAllText($sourceWide)
$beginMarker = '<!-- hardware-obsidian-copilot:begin -->'
$endMarker = '<!-- hardware-obsidian-copilot:end -->'
$managedBlock = "$beginMarker`r`n$wideContent`r`n$endMarker"

New-Item -ItemType Directory -Force $githubDst | Out-Null

if (-not (Test-Path -LiteralPath $targetWide)) {
    [IO.File]::WriteAllText($targetWide, "$managedBlock`r`n", (New-Object Text.UTF8Encoding($false)))
    $copied.Add($targetWide)
}
else {
    $existing = [IO.File]::ReadAllText($targetWide)
    $pattern = '(?s)' + [regex]::Escape($beginMarker) + '.*?' + [regex]::Escape($endMarker)

    if ($existing -match $pattern) {
        if ($Force) {
            $updated = [regex]::Replace($existing, $pattern, $managedBlock)
            [IO.File]::WriteAllText($targetWide, $updated, (New-Object Text.UTF8Encoding($false)))
            $copied.Add($targetWide)
        }
        else {
            $skipped.Add($targetWide)
        }
    }
    else {
        $prefix = if ($existing.EndsWith("`n") -or $existing.EndsWith("`r")) { '' } else { "`r`n" }
        $updated = $existing + $prefix + "`r`n" + $managedBlock + "`r`n"
        [IO.File]::WriteAllText($targetWide, $updated, (New-Object Text.UTF8Encoding($false)))
        $copied.Add($targetWide)
    }
}

function Merge-ManagedFileBlock {
    param(
        [Parameter(Mandatory = $true)][string]$Source,
        [Parameter(Mandatory = $true)][string]$Destination,
        [Parameter(Mandatory = $true)][string]$BeginMarker,
        [Parameter(Mandatory = $true)][string]$EndMarker
    )

    $content = [IO.File]::ReadAllText($Source).TrimEnd()
    $pattern = '(?s)' + [regex]::Escape($BeginMarker) + '.*?' + [regex]::Escape($EndMarker)

    if (-not (Test-Path -LiteralPath $Destination)) {
        [IO.File]::WriteAllText(
            $Destination,
            "$content`r`n",
            (New-Object Text.UTF8Encoding($false))
        )
        return 'created'
    }

    $existing = [IO.File]::ReadAllText($Destination)
    if ($existing -match $pattern) {
        if (-not $Force) {
            return 'skipped'
        }
        $updated = [regex]::Replace($existing, $pattern, $content)
        [IO.File]::WriteAllText($Destination, $updated, (New-Object Text.UTF8Encoding($false)))
        return 'updated'
    }

    $prefix = if ($existing.EndsWith("`n") -or $existing.EndsWith("`r")) { '' } else { "`r`n" }
    [IO.File]::WriteAllText(
        $Destination,
        $existing + $prefix + "`r`n" + $content + "`r`n",
        (New-Object Text.UTF8Encoding($false))
    )
    return 'appended'
}

$gitStatus = 'not requested'
if ($SetupGit) {
    $gitCommand = Get-Command 'git' -ErrorAction SilentlyContinue
    if ($null -eq $gitCommand) {
        throw 'git was not found in PATH.'
    }

    if (-not (Test-Path -LiteralPath (Join-Path $dst '.git'))) {
        & git -C $dst init
        if ($LASTEXITCODE -ne 0) {
            throw 'git init failed.'
        }
        $gitStatus = 'initialized'
    }
    else {
        $gitStatus = 'existing repository'
    }

    $gitignoreDst = Join-Path $dst '.gitignore'
    $mergeResult = Merge-ManagedFileBlock `
        -Source $gitignoreSource `
        -Destination $gitignoreDst `
        -BeginMarker '# hardware-obsidian-git:begin' `
        -EndMarker '# hardware-obsidian-git:end'

    if ($mergeResult -in @('created', 'updated', 'appended')) {
        $copied.Add($gitignoreDst)
    }
    else {
        $skipped.Add($gitignoreDst)
    }
    $gitStatus = "$gitStatus; .gitignore=$mergeResult"
}

$scheduledTaskStatus = 'not requested'
if ($RegisterDailyTask) {
    if (-not (Test-Path -LiteralPath (Join-Path $dst '.git'))) {
        throw 'A local Git repository is required before registering the daily task. Use -SetupGit.'
    }

    $copilotCommand = Get-Command 'copilot' -ErrorAction SilentlyContinue
    if ($null -eq $copilotCommand) {
        throw 'GitHub Copilot CLI was not found. Install and authenticate copilot before registering the daily task.'
    }

    $dailyScript = Join-Path $notesDst 'tools\daily-maintenance.ps1'
    if (-not (Test-Path -LiteralPath $dailyScript)) {
        throw "Daily maintenance script was not installed: $dailyScript"
    }

    $taskTime = [datetime]::ParseExact($DailyAt, 'HH:mm', [Globalization.CultureInfo]::InvariantCulture)
    if ([string]::IsNullOrWhiteSpace($TaskName)) {
        $leaf = Split-Path -Leaf $dst
        $safeLeaf = $leaf -replace '[^A-Za-z0-9._-]', '-'
        $TaskName = "HardwareObsidianDailyMaintenance-$safeLeaf"
    }

    $arguments = '-NoProfile -ExecutionPolicy Bypass -File "{0}" -Vault "{1}" -RunCopilot -Commit' -f $dailyScript, $dst
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $arguments -WorkingDirectory $dst
    $trigger = New-ScheduledTaskTrigger -Daily -At $taskTime
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $action `
        -Trigger $trigger `
        -Description 'Daily Markdown maintenance for the hardware Obsidian vault.' `
        -Force | Out-Null

    $scheduledTaskStatus = "$TaskName at $DailyAt"
}

Write-Host ''
Write-Host '=== hardware-obsidian-copilot-template 安装完成 ==='
Write-Host "目标: $dst"
Write-Host '新增/更新:'
if ($copied.Count -eq 0) {
    Write-Host '  无'
}
else {
    $copied | Sort-Object -Unique | ForEach-Object {
        Write-Host "  $_"
    }
}

Write-Host '跳过已存在:'
if ($skipped.Count -eq 0) {
    Write-Host '  无'
}
else {
    $skipped | Sort-Object -Unique | ForEach-Object {
        Write-Host "  $_"
    }
}

Write-Host ''
Write-Host '未触碰 00～09 业务文件夹。'
Write-Host "本地 Git : $gitStatus"
Write-Host "每日任务 : $scheduledTaskStatus"
Write-Host '下一步: 用 Obsidian 打开项目根目录，并在 GitHub Copilot workspace 中打开同一目录。'
