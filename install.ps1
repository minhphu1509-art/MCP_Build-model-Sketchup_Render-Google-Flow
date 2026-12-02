<#
.SYNOPSIS
    Trinh cai dat tu dong 1-click cho MCP Server: SketchUp + Gemini Web / Google Flow (Chrome CDP, khong can API key).
.DESCRIPTION
    - Kiem tra Python >= 3.10 va uv/uvx
    - Tao moi truong ao .venv va cai dat thu vien tu requirements.txt (fastmcp, playwright, pillow)
    - Sao luu va tu dong gop cau hinh vao %USERPROFILE%\.gemini\config\mcp_config.json
    - Chay kiem thu nghiem thu MCP stdio
#>

[CmdletBinding()]
param(
    [string]$ChromeCdpUrl = "http://127.0.0.1:9222",
    [switch]$SkipConfigMerge
)

$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path $PSScriptRoot).Path

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  CAI DAT MCP: SKETCHUP + GEMINI WEB / FLOW (NO API KEY)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Thu muc du an: $ProjectRoot"

# 1. Kiem tra Python >= 3.10
Write-Host "`n[1/6] Kiem tra Python..." -ForegroundColor Yellow
$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCmd) {
    throw "Khong tim thay Python trong PATH. Vui long cai Python 3.10+ tai https://www.python.org/downloads/ (nho tich 'Add python.exe to PATH')."
}
$pyVersionRaw = (& python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}')").Trim()
$pyMajor = [int](& python -c "import sys; print(sys.version_info.major)")
$pyMinor = [int](& python -c "import sys; print(sys.version_info.minor)")
if ($pyMajor -lt 3 -or ($pyMajor -eq 3 -and $pyMinor -lt 10)) {
    throw "Can Python 3.10 tro len. Phien ban hien tai: $pyVersionRaw"
}
Write-Host "  OK: Python $pyVersionRaw" -ForegroundColor Green

# 2. Kiem tra / cai dat uvx (cho sketchup-mcp)
Write-Host "`n[2/6] Kiem tra uv / uvx..." -ForegroundColor Yellow
$uvxCmd = Get-Command uvx -ErrorAction SilentlyContinue
if (-not $uvxCmd) {
    Write-Host "  Chua co uvx. Dang cai dat 'uv' qua pip..."
    & python -m pip install --upgrade uv
    $uvxCmd = Get-Command uvx -ErrorAction SilentlyContinue
}
$uvxPath = if ($uvxCmd) { $uvxCmd.Source } else { "$env:USERPROFILE\.local\bin\uvx.exe" }
if (-not (Test-Path $uvxPath)) {
    $fallbackUvx = Join-Path (Split-Path $pythonCmd.Source) "Scripts\uvx.exe"
    if (Test-Path $fallbackUvx) { $uvxPath = $fallbackUvx }
}
Write-Host "  OK: uvx tai $uvxPath" -ForegroundColor Green

# 3. Tao .venv va cai dat thu vien
Write-Host "`n[3/6] Khoi tao moi truong ao .venv va cai dat thu vien..." -ForegroundColor Yellow
$venvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    & python -m venv (Join-Path $ProjectRoot ".venv")
}
& $venvPython -m pip install --upgrade pip --quiet
& $venvPython -m pip install -r (Join-Path $ProjectRoot "requirements.txt")
Write-Host "  OK: Da cai dat fastmcp, playwright, pillow (ket noi Chrome that qua CDP, khong can tai Chromium)." -ForegroundColor Green

# 4. Dong goi extension SketchUp de nguoi dung co the cai tu Extension Manager
Write-Host "`n[4/6] Tao goi plugin SketchUp (.rbz)..." -ForegroundColor Yellow
$packageScript = Join-Path $ProjectRoot "scripts\package_sketchup_extension.ps1"
& $packageScript
Write-Host "  OK: Co the cai goi RBZ trong SketchUp > Extension Manager > Install Extension." -ForegroundColor Green

# 5. Gop cau hinh vao %USERPROFILE%\.gemini\config\mcp_config.json
if (-not $SkipConfigMerge) {
    Write-Host "`n[5/6] Cap nhat cau hinh Google Antigravity (mcp_config.json)..." -ForegroundColor Yellow
    $configDir = Join-Path $env:USERPROFILE ".gemini\config"
    $configPath = Join-Path $configDir "mcp_config.json"
    New-Item -ItemType Directory -Path $configDir -Force | Out-Null

    if (Test-Path $configPath) {
        $backupPath = "$configPath.bak"
        Copy-Item -Path $configPath -Destination $backupPath -Force
        Write-Host "  Da sao luu file goc sang: $backupPath"
        $configObj = Get-Content -Path $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
    } else {
        $configObj = [PSCustomObject]@{ mcpServers = [PSCustomObject]@{} }
    }

    if (-not $configObj.mcpServers) {
        $configObj | Add-Member -NotePropertyName "mcpServers" -NotePropertyValue ([PSCustomObject]@{}) -Force
    }

    $sketchupEntry = [PSCustomObject]@{
        command = $uvxPath
        args    = @("sketchup-mcp")
    }

    $geminiEntry = [PSCustomObject]@{
        command        = $venvPython
        args           = @((Join-Path $ProjectRoot "server.py"))
        env            = [PSCustomObject]@{
            CHROME_CDP_URL  = $ChromeCdpUrl
            GEMINI_WEB_URL  = "https://gemini.google.com/app"
            FLOW_WEB_URL    = "https://flow.google.com"
            ARCH_INPUT_DIR  = (Join-Path $ProjectRoot "inputs")
            ARCH_OUTPUT_DIR = (Join-Path $ProjectRoot "outputs")
            PYTHONUTF8      = "1"
        }
        timeoutSeconds = 600
    }

    $configObj.mcpServers | Add-Member -NotePropertyName "sketchup" -NotePropertyValue $sketchupEntry -Force
    $configObj.mcpServers | Add-Member -NotePropertyName "gemini-arch-studio" -NotePropertyValue $geminiEntry -Force

    $jsonOutput = $configObj | ConvertTo-Json -Depth 10
    [System.IO.File]::WriteAllText($configPath, $jsonOutput, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "  OK: Da gop 'sketchup' va 'gemini-arch-studio' (Chrome CDP) vao $configPath" -ForegroundColor Green
}

# 6. Chay kiem thu nghiem thu
Write-Host "`n[6/6] Chay kiem thu nghiem thu MCP Server..." -ForegroundColor Yellow
& $venvPython (Join-Path $ProjectRoot "tests\test_mcp_smoke.py")

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "  CAI DAT HOAN TAT (KHONG CAN API KEY)!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Cach su dung:" -ForegroundColor Yellow
Write-Host "  1. Cai dist\PhuDong-SketchUp-MCP-Bridge-1.6.0.rbz trong SketchUp > Extension Manager > Install Extension." -ForegroundColor Cyan
Write-Host "  2. Trong SketchUp, chon Extensions/Plugins > MCP Server > Start Server." -ForegroundColor Cyan
Write-Host "  3. Nhay dup 'start_chrome_debug.bat' de mo Chrome cong 9222 va dang nhap Google/Flow." -ForegroundColor Cyan
Write-Host "  4. Khoi dong lai MCP host (Codex, Antigravity, Claude Code hoac Cursor) va su dung." -ForegroundColor Cyan
