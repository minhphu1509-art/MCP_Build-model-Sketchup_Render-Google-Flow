@echo off
chcp 65001 >nul
echo Dang khoi chay trinh cai dat MCP Server (SketchUp + Gemini AI + Veo 3.1)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [LOI] Qua trinh cai dat gap su co. Vui long xem chi tiet o tren.
    pause
    exit /b %ERRORLEVEL%
)
echo.
pause
