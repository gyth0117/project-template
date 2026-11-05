param(
    [Parameter(Mandatory = $true)]
    [int]$ProcessId,

    [Parameter(Mandatory = $true)]
    [string]$Document,

    [Parameter(Mandatory = $true)]
    [string]$DisplayedSha256,

    [Parameter(Mandatory = $true)]
    [string]$Output,

    [ValidateSet("fit", "detail")]
    [string]$ZoomMode = "fit"
)

$ErrorActionPreference = "Stop"

$documentPath = (Resolve-Path -LiteralPath $Document).Path
$diskHash = (Get-FileHash -LiteralPath $documentPath -Algorithm SHA256).Hash.ToLowerInvariant()
$displayedHash = $DisplayedSha256.Trim().ToLowerInvariant()
if (-not $displayedHash.StartsWith("sha256:")) {
    $displayedHash = "sha256:$displayedHash"
}
$diskHashWithPrefix = "sha256:$diskHash"
if ($displayedHash -ne $diskHashWithPrefix) {
    throw "Displayed document hash does not match the disk file."
}

$process = Get-Process -Id $ProcessId -ErrorAction Stop
$handle = $process.MainWindowHandle
if ($handle -eq [IntPtr]::Zero) {
    throw "LTspice process $ProcessId has no visible main window."
}

Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class WindowCaptureNative {
    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left; public int Top; public int Right; public int Bottom; }
    [DllImport("user32.dll")]
    public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
}
"@

$rect = New-Object WindowCaptureNative+RECT
if (-not [WindowCaptureNative]::GetWindowRect($handle, [ref]$rect)) {
    throw "GetWindowRect failed."
}
$width = $rect.Right - $rect.Left
$height = $rect.Bottom - $rect.Top
if ($width -lt 200 -or $height -lt 150) {
    throw "LTspice window is too small or off-screen."
}

$outputPath = [IO.Path]::GetFullPath($Output)
$outputDir = [IO.Path]::GetDirectoryName($outputPath)
[IO.Directory]::CreateDirectory($outputDir) | Out-Null

$bitmap = New-Object System.Drawing.Bitmap $width, $height
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
try {
    $graphics.CopyFromScreen($rect.Left, $rect.Top, 0, 0, $bitmap.Size)
    $bitmap.Save($outputPath, [System.Drawing.Imaging.ImageFormat]::Png)
}
finally {
    $graphics.Dispose()
    $bitmap.Dispose()
}

$imageHash = (Get-FileHash -LiteralPath $outputPath -Algorithm SHA256).Hash.ToLowerInvariant()
$manifest = [ordered]@{
    pid = $ProcessId
    window_handle = ("0x{0:X}" -f $handle.ToInt64())
    window_title = $process.MainWindowTitle
    executable = $process.Path
    document_path = $documentPath
    disk_document_sha256 = $diskHashWithPrefix
    displayed_document_sha256 = $displayedHash
    image_path = $outputPath
    image_sha256 = "sha256:$imageHash"
    zoom_mode = $ZoomMode
    captured_at = (Get-Date).ToString("o")
}
$manifestPath = [IO.Path]::ChangeExtension($outputPath, ".json")
$manifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $manifestPath -Encoding utf8

$manifest | ConvertTo-Json -Depth 4

