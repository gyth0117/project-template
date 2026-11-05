<#
.SYNOPSIS
    spec-kit 安装器：装 specify CLI（默认用本目录 upstream/ 快照，可离线构建），
    可选立刻在目标项目里 init。

.DESCRIPTION
    - 默认源：<本目录>/upstream（github/spec-kit 固定版本快照）
    - -FromPyPI：改从 PyPI 取上游最新发布版
    - -Target：装完 CLI 后在该目录执行 `specify init --here`（就地初始化）

.EXAMPLE
    ./install.ps1
    # 只装 CLI（快照源）

.EXAMPLE
    ./install.ps1 -FromPyPI
    # 装上游最新发布版 CLI

.EXAMPLE
    ./install.ps1 -Target D:\projects\my_proj -Integration codex
    # 装 CLI + 在目标项目就地初始化（Codex 集成，skills 模式）
#>
param(
    [string]$Target,
    [string]$Integration = 'codex',
    [string]$IntegrationOptions = '--skills',
    [switch]$FromPyPI
)

$ErrorActionPreference = 'Stop'
$upstream = Join-Path $PSScriptRoot 'upstream'

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Error '未找到 uv；请先安装 uv（需 Python 3.11+）：https://docs.astral.sh/uv/'
}
if (-not $FromPyPI -and -not (Test-Path -LiteralPath (Join-Path $upstream 'pyproject.toml'))) {
    Write-Error "快照源不完整（缺 pyproject.toml）: $upstream；改用 -FromPyPI 取上游最新版"
}

# ---- 装 CLI ----
$source = if ($FromPyPI) { 'PyPI 上游最新发布版' } else { "快照 $upstream" }
Write-Host "[spec-kit] 安装 specify CLI，来源: $source"
if ($FromPyPI) {
    uv tool install --force specify-cli
}
else {
    uv tool install --force specify-cli --from $upstream
}

if (-not (Get-Command specify -ErrorAction SilentlyContinue)) {
    Write-Error 'specify 已安装但不在 PATH（uv 的 shim 目录通常为 %USERPROFILE%\.local\bin）；加入 PATH 后重试'
}
& specify --version

# ---- 可选：初始化目标项目 ----
if ($Target) {
    if (-not (Test-Path -LiteralPath $Target)) { Write-Error "目标路径不存在: $Target" }
    $dst = (Resolve-Path -LiteralPath $Target).Path
    Push-Location $dst
    try {
        specify init --here --force --non-interactive --integration $Integration --integration-options=$IntegrationOptions
    }
    finally { Pop-Location }

    Write-Host ''
    Write-Host '=== spec-kit 安装完成 ==='
    Write-Host "CLI       : $(specify --version)"
    Write-Host "项目      : $dst"
    Write-Host "集成      : $Integration（$IntegrationOptions）"
    Write-Host '下一步    : 在该项目里让 agent 依次调用 /speckit-constitution -> specify -> plan -> tasks -> implement'
}
