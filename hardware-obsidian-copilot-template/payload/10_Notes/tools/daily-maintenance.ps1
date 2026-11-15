<#
.SYNOPSIS
    Prepare and optionally execute daily Markdown maintenance.

.DESCRIPTION
    1. Finds Markdown files modified during the previous N hours.
    2. Creates a maintenance job under 10_Notes/maintenance/runs/.
    3. Optionally invokes GitHub Copilot CLI with the daily-note-maintenance skill.
    4. Optionally commits changed Markdown to the local Git repository.

    The script never commits non-Markdown files.

.EXAMPLE
    ./daily-maintenance.ps1 -Vault D:\projects\my_hardware_project

.EXAMPLE
    ./daily-maintenance.ps1 -Vault D:\projects\my_hardware_project -RunCopilot -Commit
#>
param(
    [string]$Vault = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path,
    [ValidateRange(1, 168)]
    [int]$Hours = 24,
    [switch]$RunCopilot,
    [switch]$Commit,
    [string]$Model = ''
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $Vault)) {
    throw "Vault path does not exist: $Vault"
}

$root = (Resolve-Path -LiteralPath $Vault).Path
$projectIndex = Join-Path $root 'Project.md'
$notesRoot = Join-Path $root '10_Notes'
$maintenanceRoot = Join-Path $notesRoot 'maintenance'
$runsRoot = Join-Path $maintenanceRoot 'runs'
$indexPath = Join-Path $maintenanceRoot 'index.md'

if (-not (Test-Path -LiteralPath $projectIndex)) {
    throw "Project.md was not found at the Vault root: $projectIndex"
}

New-Item -ItemType Directory -Force $runsRoot | Out-Null

$now = Get-Date
$since = $now.AddHours(-$Hours)
$stamp = $now.ToString('yyyy-MM-dd-HHmm')
$jobPath = Join-Path $runsRoot "$stamp.md"
$logPath = Join-Path $runsRoot "$stamp.log"

$maintenanceRootFull = [IO.Path]::GetFullPath($maintenanceRoot).TrimEnd('\') + '\'
$excludedRoots = @(
    ((Join-Path $root '.git') + '\'),
    ((Join-Path $root '.obsidian') + '\'),
    ((Join-Path $root '.github') + '\'),
    ((Join-Path $maintenanceRoot 'runs') + '\'),
    ((Join-Path $notesRoot 'templates') + '\'),
    ((Join-Path $notesRoot 'tools') + '\')
)
$excludedFiles = @(
    (Join-Path $root 'Project.md'),
    (Join-Path $notesRoot 'README.md')
)

$changed = @(
    Get-ChildItem -LiteralPath $root -File -Recurse -Filter '*.md' -ErrorAction SilentlyContinue |
        Where-Object {
            $full = [IO.Path]::GetFullPath($_.FullName)
            $_.LastWriteTime -ge $since -and
            -not $full.StartsWith($maintenanceRootFull, [StringComparison]::OrdinalIgnoreCase) -and
            $full -notin $excludedFiles -and
            -not ($excludedRoots | Where-Object {
                $full.StartsWith($_, [StringComparison]::OrdinalIgnoreCase)
            })
        } |
        Sort-Object FullName
)

if ($changed.Count -eq 0) {
    $message = "No Markdown changes in the previous $Hours hours."
    [IO.File]::WriteAllText($logPath, "$message`r`n", (New-Object Text.UTF8Encoding($false)))
    Write-Host $message
    exit 0
}

$relativeFiles = @(
    $changed | ForEach-Object {
        $_.FullName.Substring($root.Length).TrimStart('\', '/').Replace('\', '/')
    }
)

$fileList = ($relativeFiles | ForEach-Object { "- ``$_``" }) -join "`r`n"
$job = @"
---
maintenance_run: $stamp
window_start: $($since.ToString('yyyy-MM-ddTHH:mm:ssK'))
window_end: $($now.ToString('yyyy-MM-ddTHH:mm:ssK'))
changed_count: $($relativeFiles.Count)
---

# Daily Maintenance $($now.ToString('yyyy-MM-dd'))

## Changed Markdown

$fileList

## Required instructions

1. Read ``Project.md``.
2. Read ``.github/skills/daily-note-maintenance/SKILL.md``.
3. Process only the files listed above.
4. Fill missing safe metadata, add conservative keywords and related links,
   set ``last_maintained`` and update the managed recent-maintenance section
   in ``Project.md``.
5. Update ``10_Notes/maintenance/index.md``.
6. Do not move files into ``00`` to ``09`` automatically.
7. Do not invent technical facts or use inbox/archive material as evidence.
8. Report processed files, links added, index changes, and items requiring review.
"@

[IO.File]::WriteAllText($jobPath, $job, (New-Object Text.UTF8Encoding($false)))
Write-Host "Maintenance job: $jobPath"
Write-Host "Changed Markdown files: $($relativeFiles.Count)"

if ($RunCopilot) {
    $copilot = Get-Command 'copilot' -ErrorAction SilentlyContinue
    if ($null -eq $copilot) {
        $errorMessage = 'GitHub Copilot CLI was not found. Install and authenticate `copilot`, then rerun with -RunCopilot.'
        [IO.File]::WriteAllText($logPath, "$errorMessage`r`n", (New-Object Text.UTF8Encoding($false)))
        throw $errorMessage
    }

    $relativeJob = $jobPath.Substring($root.Length).TrimStart('\', '/').Replace('\', '/')
    $prompt = "You are running scheduled Markdown maintenance in this hardware project vault. " +
        "Read Project.md, .github/skills/daily-note-maintenance/SKILL.md, and $relativeJob. " +
        "Follow the skill exactly and process only the files listed in the job. " +
        "Preserve user meaning, preserve unknown frontmatter, do not invent facts, " +
        "do not move notes across business folders, and report all changes."

    $arguments = @(
        '-p', $prompt,
        '-s',
        '--no-ask-user',
        '--trust-folder',
        '--allow-tool=write, shell'
    )
    if ($Model) {
        $arguments += "--model=$Model"
    }

    Push-Location $root
    try {
        & $copilot.Source @arguments 2>&1 | Tee-Object -FilePath $logPath
        $copilotExit = $LASTEXITCODE
    }
    finally {
        Pop-Location
    }

    if ($copilotExit -ne 0) {
        throw "GitHub Copilot CLI failed with exit code $copilotExit. See $logPath"
    }
}
else {
    [IO.File]::WriteAllText(
        $logPath,
        "Job created but Copilot was not run. Use -RunCopilot to execute it.`r`n",
        (New-Object Text.UTF8Encoding($false))
    )
}

if (-not $Commit) {
    Write-Host 'Local Git commit skipped because -Commit was not specified.'
    exit 0
}

if (-not (Test-Path -LiteralPath (Join-Path $root '.git'))) {
    throw 'Local Git repository was not found. Initialize Git or install the template with -InitGit.'
}

Push-Location $root
try {
    & git add -A -- '*.md' '**/*.md'
    if ($LASTEXITCODE -ne 0) {
        throw 'git add failed.'
    }

    & git diff --cached --quiet
    if ($LASTEXITCODE -eq 0) {
        Write-Host 'No staged Markdown changes to commit.'
        exit 0
    }

    $message = "notes: daily maintenance $($now.ToString('yyyy-MM-dd'))"
    & git commit -m $message
    if ($LASTEXITCODE -ne 0) {
        throw 'git commit failed.'
    }
}
finally {
    Pop-Location
}

if ($indexPath -and (Test-Path -LiteralPath $indexPath)) {
    Write-Host "Maintenance index: $indexPath"
}
