@echo off
chcp 65001 >nul
setlocal

set "PROJECT_ROOT=%~dp0"
set "VENV_PY=%PROJECT_ROOT%.venv\Scripts\python.exe"

if not exist "%VENV_PY%" (
    echo [LOI] Chua cai dat moi truong .venv. Hay chay 'install.bat' truoc.
    pause
    exit /b 1
)

echo Kiem tra va tat phien ban PhuDong MCP Render cu tren cong 8765 (neu co)...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8765" ^| findstr "LISTENING"') do (
    echo   Dang dong tien trinh cu PID %%a ...
    taskkill /PID %%a /F >nul 2>&1
)

timeout /t 1 /nobreak >nul

echo Dang khoi dong PhuDong MCP Render tai http://127.0.0.1:8765 ...
start "PhuDong MCP Render" /min "%VENV_PY%" "%PROJECT_ROOT%studio_app.py"

timeout /t 2 /nobreak >nul

set "CHROME_EXE="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=%LocalAppData%\Google\Chrome\Application\chrome.exe"

if defined CHROME_EXE (
    start "" "%CHROME_EXE%" --app=http://127.0.0.1:8765 --window-size=1440,900
) else (
    start "" "http://127.0.0.1:8765"
)

endlocal
