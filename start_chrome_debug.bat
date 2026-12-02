@echo off
chcp 65001 >nul
setlocal

set "CHROME_EXE="
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=%LocalAppData%\Google\Chrome\Application\chrome.exe"

if not defined CHROME_EXE (
    echo [LOI] Khong tim thay Google Chrome tren may. Vui long cai Google Chrome truoc.
    pause
    exit /b 1
)

set "PROFILE_DIR=%LocalAppData%\ArchStudioChromeProfile"

netstat -ano | findstr "127.0.0.1:9222" | findstr "LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo Google Chrome Debug ^(CDP port 9222^) dang chay san. Khong mo them tab trung lap.
    endlocal
    exit /b 0
)

echo Dang mo Google Chrome (CDP port 9222, profile rieng)...
echo Profile: %PROFILE_DIR%
echo.
echo LUU Y: Lan dau tien hay dang nhap tai khoan cua ban tren cac tab:
echo   - https://gemini.google.com/app
echo   - https://flow.google.com
echo   - https://chatgpt.com
echo Profile se tu nho phien dang nhap cho cac lan sau.

start "" "%CHROME_EXE%" --remote-debugging-port=9222 --user-data-dir="%PROFILE_DIR%" "https://gemini.google.com/app" "https://flow.google.com" "https://chatgpt.com/"
endlocal
