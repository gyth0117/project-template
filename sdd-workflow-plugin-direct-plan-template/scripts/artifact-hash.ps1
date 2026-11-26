<#
.SYNOPSIS
    Compute the normalized SHA-256 used by the #11 approval ledger.

.DESCRIPTION
    Normalization: UTF-8, strip BOM, CRLF/CR -> LF, strip trailing whitespace
    per line, single trailing newline. Prints lowercase hex.

.EXAMPLE
    .\.sdd\scripts\artifact-hash.ps1 -Path specs\001-demo\spec.md
#>
param(
    [Parameter(Mandatory = $true)][string]$Path
)

$ErrorActionPreference = 'Stop'
$resolved = (Resolve-Path -LiteralPath $Path).Path
$bytes = [IO.File]::ReadAllBytes($resolved)
$text = [Text.Encoding]::UTF8.GetString($bytes)
$text = $text.TrimStart([char]0xFEFF)
$text = $text -replace "`r`n", "`n" -replace "`r", "`n"

$lines = $text -split "`n"
for ($i = 0; $i -lt $lines.Count; $i++) {
    $lines[$i] = $lines[$i].TrimEnd()
}
$normalized = (($lines -join "`n").TrimEnd()) + "`n"

$sha = [Security.Cryptography.SHA256]::Create()
try {
    $hash = $sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($normalized))
}
finally {
    $sha.Dispose()
}

([BitConverter]::ToString($hash) -replace '-', '').ToLowerInvariant()
