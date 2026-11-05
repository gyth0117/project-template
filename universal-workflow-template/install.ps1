<#
.SYNOPSIS
    universal-workflow 安装器：把通用核心（+选定 profile）部署到目标项目。

.DESCRIPTION
    布局（源 -> 目标）：
      skills/*                        -> <Target>/.trae/skills/
      agents/  templates/             -> <Target>/.fusion/
      WF.md  gates.md                 -> <Target>/.fusion/
      LICENSE  THIRD-PARTY-NOTICES.md -> <Target>/.fusion/   （MIT 声明随分发流转）
      profiles/README.md              -> <Target>/.fusion/profiles/
      profiles/<id>/                  -> <Target>/.fusion/profiles/<id>/

    profile.yaml（激活声明）写入规则：
      -Profiles <id>[,<id>...]   写 active_profiles: [<id>, ...]
      -Profiles none             写 active_profiles: []（纯软件）
      省略 -Profiles             不写；uw-router 首跑时询问后自行写入
      目标已存在且未加 -Force    不覆盖（警告提示）

.EXAMPLE
    ./install.ps1 -Target D:\my-proj
    # 核心 + 全部 profile，不写 profile.yaml（首跑询问）

.EXAMPLE
    ./install.ps1 -Target D:\my-proj -Profiles hw-test
    # 核心 + hw-test profile + 写入激活配置（硬件/自动化测试项目）

.EXAMPLE
    ./install.ps1 -Target D:\my-proj -Profiles none
    # 仅核心 + 空激活配置（纯软件项目）
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$Target,

    [string[]]$Profiles = @(),

    # 覆盖目标已存在的 .fusion/profile.yaml
    [switch]$Force
)

$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot

# ---- 目标解析 ----
if (-not (Test-Path -LiteralPath $Target)) {
    Write-Error "目标路径不存在: $Target（请先创建项目目录）"
}
$dst       = (Resolve-Path -LiteralPath $Target).Path
$traeSkills   = Join-Path $dst '.trae\skills'
$fusion       = Join-Path $dst '.fusion'
$fusionProfiles = Join-Path $fusion 'profiles'

# ---- profile 选择 ----
$available = @(Get-ChildItem (Join-Path $src 'profiles') -Directory |
    Select-Object -ExpandProperty Name)
$Profiles = @($Profiles | ForEach-Object { $_.Trim() } | Where-Object { $_ })

if ($Profiles -contains 'none') {
    if ($Profiles.Count -gt 1) { Write-Error '-Profiles none 不能与其他 profile 并用' }
    $toInstall  = @()
    $activeList = '[]'
}
elseif ($Profiles.Count -gt 0) {
    $missing = @($Profiles | Where-Object { $_ -notin $available })
    if ($missing.Count -gt 0) {
        Write-Error "未知 profile: $($missing -join ', ')；可用: $($available -join ', ')"
    }
    $toInstall  = $Profiles
    $activeList = "[$($Profiles -join ', ')]"
}
else {
    $toInstall  = $available
    $activeList = $null      # $null = 不写 profile.yaml
}

# ---- 复制 ----
New-Item -ItemType Directory -Force $traeSkills, $fusion, $fusionProfiles | Out-Null

Copy-Item -Path (Join-Path $src 'skills\*') -Destination $traeSkills -Recurse -Force
Copy-Item -Path (Join-Path $src 'agents'), (Join-Path $src 'templates') `
    -Destination $fusion -Recurse -Force
Copy-Item -Path (Join-Path $src 'WF.md'), (Join-Path $src 'gates.md'), `
    (Join-Path $src 'LICENSE'), (Join-Path $src 'THIRD-PARTY-NOTICES.md') `
    -Destination $fusion -Force
Copy-Item -Path (Join-Path $src 'profiles\README.md') -Destination $fusionProfiles -Force

foreach ($p in $toInstall) {
    Copy-Item -Path (Join-Path $src "profiles\$p") -Destination $fusionProfiles -Recurse -Force
}

# ---- profile.yaml（激活声明）----
$profileYaml = Join-Path $fusion 'profile.yaml'
if ($null -ne $activeList) {
    if (Test-Path -LiteralPath $profileYaml) {
        if ($Force) {
            [IO.File]::WriteAllText($profileYaml, "active_profiles: $activeList`n")
            Write-Host "[覆盖] profile.yaml -> active_profiles: $activeList（-Force）"
        }
        else {
            Write-Warning "已存在 profile.yaml，未覆盖（加 -Force 强制）: $profileYaml"
        }
    }
    else {
        [IO.File]::WriteAllText($profileYaml, "active_profiles: $activeList`n")
        Write-Host "[写入] profile.yaml -> active_profiles: $activeList"
    }
}

# ---- 清理 __pycache__（源侧缓存不带入目标）----
Get-ChildItem $fusion, $traeSkills -Recurse -Directory -Filter '__pycache__' `
    -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force

# ---- 安装摘要 ----
$skillCount = @(Get-ChildItem $traeSkills -Directory).Count
Write-Host ''
Write-Host '=== universal-workflow 安装完成 ==='
Write-Host "目标      : $dst"
Write-Host "核心      : $skillCount 个 uw-* skills -> .trae/skills/"
Write-Host "            agents/ templates/ WF.md gates.md LICENSE THIRD-PARTY-NOTICES.md -> .fusion/"
Write-Host "机制规范  : profiles/README.md -> .fusion/profiles/"
if ($toInstall.Count -gt 0) {
    Write-Host "profile   : $($toInstall -join ', ') -> .fusion/profiles/"
}
else {
    Write-Host 'profile   : 未安装（纯软件核心）'
}
if ($null -eq $activeList) {
    Write-Host '激活声明  : 未写 profile.yaml（uw-router 首跑时询问）'
}
Write-Host '下一步    : 在 TRAE 中说「启动 universal workflow」-> 触发 uw-router'
