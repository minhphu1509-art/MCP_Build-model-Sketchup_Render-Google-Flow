param(
  [switch]$Silent
)

$ErrorActionPreference = 'SilentlyContinue'
$appName = 'PhuDong MCP Render'

$desktopLnk = Join-Path ([Environment]::GetFolderPath('Desktop')) "$appName.lnk"
if (Test-Path -LiteralPath $desktopLnk) {
  Remove-Item -LiteralPath $desktopLnk -Force
}

$startMenuDir = Join-Path ([Environment]::GetFolderPath('Programs')) $appName
if (Test-Path -LiteralPath $startMenuDir) {
  Remove-Item -LiteralPath $startMenuDir -Recurse -Force
}

$regPath = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\PhuDongMCPRender'
if (Test-Path -LiteralPath $regPath) {
  Remove-Item -LiteralPath $regPath -Recurse -Force
}

if (-not $Silent) {
  Add-Type -AssemblyName System.Windows.Forms
  [System.Windows.Forms.MessageBox]::Show(
    "Da go cai dat loi tat Desktop, Start Menu va dang ky Windows cua PhuDong MCP Render.`n(Du lieu du an va thu muc outputs/ van duoc giu nguyen.)",
    "Go cai dat PhuDong MCP Render",
    [System.Windows.Forms.MessageBoxButtons]::OK,
    [System.Windows.Forms.MessageBoxIcon]::Information
  ) | Out-Null
}
