<#
.SYNOPSIS
    硬件项目 Obsidian + GitHub Copilot 工作区安装器。

.DESCRIPTION
    只向已有硬件项目根目录增加：
      10_Notes/                               -> <Target>/10_Notes/
      .github/instructions/*.instructions.md  -> <Target>/.github/instructions/
      repository-wide Copilot section         -> <Target>/.github/copilot-instructions.md

    不创建、移动或修改 00～09 业务文件夹。

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_hardware_project

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_hardware_project -Force
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$Target,

    # 覆盖模板管理的 10_Notes 文件和路径级指令；仓库级 Copilot 指令只替换 marker 段。
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$payload = Join-Path $src 'payload'
$notesSrc = Join-Path $payload '10_Notes'
$githubSrc = Join-Path $payload '.github'

if (-not (Test-Path -LiteralPath $Target)) {
    throw "目标路径不存在: $Target"
}

$dst = (Resolve-Path -LiteralPath $Target).Path
$notesDst = Join-Path $dst '10_Notes'
$githubDst = Join-Path $dst '.github'
$instructionsDst = Join-Path $githubDst 'instructions'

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

New-Item -ItemType Directory -Force $notesDst, $instructionsDst | Out-Null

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
Write-Host '下一步: 用 Obsidian 打开项目根目录，并在 GitHub Copilot workspace 中打开同一目录。'
