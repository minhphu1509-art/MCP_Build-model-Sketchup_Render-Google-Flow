param(
  [Parameter(Mandatory = $true)]
  [ValidateSet('status', 'launch', 'new_chat', 'render_image')]
  [string]$Action,

  [string]$ShortcutPath = "C:\Users\minhp\OneDrive\Máy tính\Gemini.lnk",
  [string]$ExePath = "",
  [string]$DownloadsDir = "",
  [string]$PayloadFile = "",
  [switch]$RestartIfNeeded
)

$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;

public static class GeminiWin32 {
  public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);

  [DllImport("user32.dll")]
  public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);

  [DllImport("user32.dll")]
  public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);

  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);

  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern int GetClassName(IntPtr hWnd, StringBuilder lpClassName, int nMaxCount);

  [DllImport("user32.dll")]
  public static extern bool IsWindowVisible(IntPtr hWnd);

  [DllImport("user32.dll")]
  public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);

  [DllImport("user32.dll")]
  public static extern bool SetForegroundWindow(IntPtr hWnd);

  [DllImport("user32.dll")]
  public static extern bool BringWindowToTop(IntPtr hWnd);

  [DllImport("user32.dll")]
  public static extern IntPtr GetForegroundWindow();

  [DllImport("user32.dll")]
  public static extern bool AttachThreadInput(uint idAttach, uint idAttachTo, bool fAttach);

  [DllImport("kernel32.dll")]
  public static extern uint GetCurrentThreadId();

  [DllImport("user32.dll")]
  public static extern bool SetCursorPos(int X, int Y);

  [DllImport("user32.dll")]
  public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, UIntPtr dwExtraInfo);

  [DllImport("user32.dll")]
  public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);

  [DllImport("user32.dll")]
  public static extern bool SetProcessDpiAwarenessContext(IntPtr dpiContext);

  [DllImport("user32.dll")]
  public static extern bool SetProcessDPIAware();

  public const int SW_RESTORE = 9;
  public const uint MOUSEEVENTF_LEFTDOWN = 0x0002;
  public const uint MOUSEEVENTF_LEFTUP = 0x0004;
  public const uint KEYEVENTF_KEYUP = 0x0002;
  public const byte VK_CONTROL = 0x11;
  public const byte VK_SHIFT = 0x10;
  public const byte VK_RETURN = 0x0D;
  public const byte VK_V = 0x56;
  public const byte VK_O = 0x4F;

  public static void SendCtrlV() {
    keybd_event(VK_CONTROL, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(40);
    keybd_event(VK_V, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(40);
    keybd_event(VK_V, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
    System.Threading.Thread.Sleep(40);
    keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
  }

  public static void SendEnter() {
    keybd_event(VK_RETURN, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(40);
    keybd_event(VK_RETURN, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
  }

  public static void SendCtrlEnter() {
    keybd_event(VK_CONTROL, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(40);
    keybd_event(VK_RETURN, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(40);
    keybd_event(VK_RETURN, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
    System.Threading.Thread.Sleep(40);
    keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
  }

  public static void SendCtrlShiftO() {
    keybd_event(VK_CONTROL, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(30);
    keybd_event(VK_SHIFT, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(30);
    keybd_event(VK_O, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(30);
    keybd_event(VK_O, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
    System.Threading.Thread.Sleep(30);
    keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
    System.Threading.Thread.Sleep(30);
    keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
  }

  public static void EnableDpiAwareness() {
    try {
      // DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = -4
      if (!SetProcessDpiAwarenessContext(new IntPtr(-4))) {
        SetProcessDPIAware();
      }
    } catch {
      try { SetProcessDPIAware(); } catch { }
    }
  }

  public static void ClickAt(int x, int y) {
    SetCursorPos(x, y);
    System.Threading.Thread.Sleep(80);
    mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, UIntPtr.Zero);
    System.Threading.Thread.Sleep(50);
    mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, UIntPtr.Zero);
  }
}
"@

[GeminiWin32]::EnableDpiAwareness()

function Emit-Json($obj) {
  $obj | ConvertTo-Json -Depth 6 -Compress
}

function Resolve-GeminiExecutable([string]$lnkPath, [string]$fallbackExe) {
  if ($lnkPath -and (Test-Path -LiteralPath $lnkPath)) {
    try {
      $wsh = New-Object -ComObject WScript.Shell
      $sc = $wsh.CreateShortcut($lnkPath)
      if ($sc.TargetPath -and (Test-Path -LiteralPath $sc.TargetPath)) {
        return $sc.TargetPath
      }
    } catch {
      # Fall through to fallback paths
    }
  }
  if ($fallbackExe -and (Test-Path -LiteralPath $fallbackExe)) {
    return $fallbackExe
  }
  $defaultExe = Join-Path $env:LOCALAPPDATA "Google\Gemini\Gemini.exe"
  if (Test-Path -LiteralPath $defaultExe) {
    return $defaultExe
  }
  return $null
}

function Find-GeminiMainWindow() {
  $procs = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -eq 'Gemini' }
  if (-not $procs) {
    return $null
  }
  $pids = @($procs.Id)
  $found = [System.Collections.Generic.List[object]]::new()

  [GeminiWin32]::EnumWindows({
    param($hWnd, $lParam)
    $pidVal = [uint32]0
    [GeminiWin32]::GetWindowThreadProcessId($hWnd, [ref]$pidVal) | Out-Null
    if ($pids -contains [int]$pidVal) {
      $cls = New-Object System.Text.StringBuilder 256
      [GeminiWin32]::GetClassName($hWnd, $cls, 256) | Out-Null
      if ($cls.ToString() -eq 'Chrome_WidgetWin_1') {
        $title = New-Object System.Text.StringBuilder 256
        [GeminiWin32]::GetWindowText($hWnd, $title, 256) | Out-Null
        $vis = [GeminiWin32]::IsWindowVisible($hWnd)
        $found.Add([PSCustomObject]@{
          ProcessId = [int]$pidVal
          Hwnd = $hWnd
          Visible = $vis
          Title = $title.ToString()
        })
      }
    }
    return $true
  }, [IntPtr]::Zero) | Out-Null

  $visible = $found | Where-Object { $_.Visible -and $_.Title -match 'Gemini' } | Select-Object -First 1
  if ($visible) { return $visible }
  $anyVisible = $found | Where-Object { $_.Visible } | Select-Object -First 1
  if ($anyVisible) { return $anyVisible }
  return ($found | Select-Object -First 1)
}

function Get-UiaRoot($winInfo) {
  if (-not $winInfo) { return $null }
  return [System.Windows.Automation.AutomationElement]::FromHandle([IntPtr]$winInfo.Hwnd)
}

function Get-AllDescendants($root) {
  if (-not $root) { return @() }
  return $root.FindAll(
    [System.Windows.Automation.TreeScope]::Descendants,
    [System.Windows.Automation.Condition]::TrueCondition
  )
}

function Find-PromptInput($all) {
  for ($i = 0; $i -lt $all.Count; $i++) {
    $el = $all.Item($i)
    $ct = $el.Current.ControlType.ProgrammaticName
    if ($ct -ne 'ControlType.Edit') { continue }
    $name = $el.Current.Name
    $cls = $el.Current.ClassName
    if (
      $cls -match 'ql-editor|rich-textarea|new-input-ui' -or
      $name -match 'Enter a prompt|Ask Gemini|Nhập câu lệnh|Hỏi Gemini'
    ) {
      return $el
    }
  }
  return $null
}

function Find-ElementByNamePattern($all, [string[]]$controlTypes, [string]$pattern) {
  for ($i = 0; $i -lt $all.Count; $i++) {
    $el = $all.Item($i)
    $ct = $el.Current.ControlType.ProgrammaticName -replace '^ControlType\.', ''
    if ($controlTypes -contains $ct) {
      $name = $el.Current.Name
      if ($name -and ($name -match $pattern)) {
        return $el
      }
    }
  }
  return $null
}

function Find-AllElementsByNamePattern($all, [string[]]$controlTypes, [string]$pattern) {
  $matches = [System.Collections.Generic.List[object]]::new()
  for ($i = 0; $i -lt $all.Count; $i++) {
    $el = $all.Item($i)
    $ct = $el.Current.ControlType.ProgrammaticName -replace '^ControlType\.', ''
    if ($controlTypes -contains $ct) {
      $name = $el.Current.Name
      if ($name -and ($name -match $pattern)) {
        $matches.Add($el)
      }
    }
  }
  return $matches
}

function Find-LargeContentImages($all) {
  $images = [System.Collections.Generic.List[object]]::new()
  for ($i = 0; $i -lt $all.Count; $i++) {
    $el = $all.Item($i)
    $ct = $el.Current.ControlType.ProgrammaticName
    if ($ct -ne 'ControlType.Image') { continue }
    $rect = $el.Current.BoundingRectangle
    if ($rect -and $rect.Width -ge 220 -and $rect.Height -ge 150 -and -not $el.Current.IsOffscreen) {
      $images.Add($el)
    }
  }
  return $images
}

function Invoke-ElementPattern($el) {
  if (-not $el) { return $false }
  try {
    $invoke = $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
    if ($invoke) {
      $invoke.Invoke()
      return $true
    }
  } catch {
    return $false
  }
  return $false
}

function Click-Element($el, [bool]$preferInvoke = $false) {
  if (-not $el) { return $false }
  if ($preferInvoke) {
    if (Invoke-ElementPattern $el) { return $true }
  }
  $rect = $el.Current.BoundingRectangle
  if ($rect -and $rect.Width -gt 0 -and $rect.Height -gt 0 -and -not [double]::IsInfinity($rect.X)) {
    $cx = [int]([Math]::Round($rect.X + ($rect.Width / 2.0)))
    $cy = [int]([Math]::Round($rect.Y + ($rect.Height / 2.0)))
    [GeminiWin32]::ClickAt($cx, $cy)
    return $true
  }
  return (Invoke-ElementPattern $el)
}

function Find-SendButton($all, $promptBox = $null) {
  $namePattern = '(Send message|Send prompt|Send|Submit|Gửi tin nhắn|Gửi câu lệnh|Gửi yêu cầu|Gửi đi|^Gửi$)'
  $classPattern = 'send-button|send-btn|submit-button|submit-btn'
  $excludePattern = '(Stop|Dừng|Microphone|Micrô|Mic|Upload|Tải lên|Add file|Thêm tệp|Attach|Đính kèm|Tools|Công cụ|Canvas|Menu|Close|Đóng)'

  $matchedEnabled = [System.Collections.Generic.List[object]]::new()
  $matchedAny = [System.Collections.Generic.List[object]]::new()

  for ($i = 0; $i -lt $all.Count; $i++) {
    $el = $all.Item($i)
    $ct = $el.Current.ControlType.ProgrammaticName -replace '^ControlType\.', ''
    if ($ct -ne 'Button') { continue }
    if ($el.Current.IsOffscreen) { continue }
    $rect = $el.Current.BoundingRectangle
    if (-not $rect -or $rect.Width -le 4 -or $rect.Height -le 4 -or [double]::IsInfinity($rect.X)) { continue }

    $name = [string]$el.Current.Name
    $help = [string]$el.Current.HelpText
    $cls = [string]$el.Current.ClassName
    $aid = [string]$el.Current.AutomationId

    if ($name -and ($name -match $excludePattern)) { continue }

    $isMatch = (
      ($name -and ($name -match $namePattern)) -or
      ($help -and ($help -match $namePattern)) -or
      ($cls -and ($cls -match $classPattern)) -or
      ($aid -and ($aid -match $classPattern))
    )
    if ($isMatch) {
      $matchedAny.Add($el)
      if ($el.Current.IsEnabled) {
        $matchedEnabled.Add($el)
      }
    }
  }

  # Ưu tiên nút đang bật và nằm thấp nhất / ngoài cùng bên phải (nút mũi tên trong thanh soạn thảo)
  if ($matchedEnabled.Count -gt 0) {
    return ($matchedEnabled | Sort-Object { $_.Current.BoundingRectangle.Bottom }, { $_.Current.BoundingRectangle.Right } -Descending | Select-Object -First 1)
  }

  # Fallback theo vị trí hình học: tìm nút bật nằm bên phải / góc dưới phải của ô prompt
  if ($promptBox) {
    $pRect = $promptBox.Current.BoundingRectangle
    if ($pRect -and $pRect.Width -gt 0 -and -not [double]::IsInfinity($pRect.X)) {
      $spatialCandidates = [System.Collections.Generic.List[object]]::new()
      for ($i = 0; $i -lt $all.Count; $i++) {
        $el = $all.Item($i)
        $ct = $el.Current.ControlType.ProgrammaticName -replace '^ControlType\.', ''
        if ($ct -ne 'Button' -or $el.Current.IsOffscreen -or -not $el.Current.IsEnabled) { continue }
        $rect = $el.Current.BoundingRectangle
        if (-not $rect -or $rect.Width -lt 20 -or $rect.Height -lt 20 -or $rect.Width -gt 90 -or $rect.Height -gt 90 -or [double]::IsInfinity($rect.X)) { continue }

        $name = [string]$el.Current.Name
        if ($name -and ($name -match $excludePattern)) { continue }

        $nearVertical = ($rect.Top -ge ($pRect.Top - 40)) -and ($rect.Bottom -le ($pRect.Bottom + 130))
        $onRightSide = ($rect.Left -ge ($pRect.Left + ($pRect.Width * 0.55))) -and ($rect.Right -le ($pRect.Right + 140))
        if ($nearVertical -and $onRightSide) {
          $spatialCandidates.Add($el)
        }
      }
      if ($spatialCandidates.Count -gt 0) {
        return ($spatialCandidates | Sort-Object { $_.Current.BoundingRectangle.Right }, { $_.Current.BoundingRectangle.Bottom } -Descending | Select-Object -First 1)
      }
    }
  }

  if ($matchedAny.Count -gt 0) {
    return ($matchedAny | Sort-Object { $_.Current.BoundingRectangle.Bottom }, { $_.Current.BoundingRectangle.Right } -Descending | Select-Object -First 1)
  }
  return $null
}

function Test-GeminiGenerating($all) {
  $stopBtn = Find-ElementByNamePattern $all @('Button') '(Stop response|Stop generating|Stop|Dừng trả lời|Dừng tạo|^Dừng$)'
  return ($null -ne $stopBtn -and -not $stopBtn.Current.IsOffscreen)
}

function Submit-GeminiComposer($win, $root, [int]$waitReadySec = 15) {
  # Đợi ảnh tải xong và nút mũi tên Gửi chuyển sang trạng thái sẵn sàng (IsEnabled = true)
  $readyDeadline = (Get-Date).AddSeconds($waitReadySec)
  $sendBtn = $null
  $freshPrompt = $null
  while ((Get-Date) -lt $readyDeadline) {
    $allNow = Get-AllDescendants $root
    $freshPrompt = Find-PromptInput $allNow
    $sendBtn = Find-SendButton $allNow $freshPrompt
    if ($sendBtn -and $sendBtn.Current.IsEnabled) {
      break
    }
    Start-Sleep -Milliseconds 450
  }

  for ($attempt = 1; $attempt -le 4; $attempt++) {
    Focus-GeminiWindow $win
    $allTry = Get-AllDescendants $root
    $freshPrompt = Find-PromptInput $allTry
    $sendBtn = Find-SendButton $allTry $freshPrompt

    if ($attempt -eq 1 -and $sendBtn -and $sendBtn.Current.IsEnabled) {
      # Cách 1: Click trực tiếp bằng tọa độ DPI chuẩn vào nút mũi tên Gửi
      Click-Element $sendBtn $false | Out-Null
    } elseif ($attempt -eq 2 -and $sendBtn -and $sendBtn.Current.IsEnabled) {
      # Cách 2: Kích hoạt qua UIA InvokePattern (không phụ thuộc chuột)
      if (-not (Invoke-ElementPattern $sendBtn)) {
        Click-Element $sendBtn $false | Out-Null
      }
    } elseif ($attempt -eq 3) {
      # Cách 3: Focus lại ô prompt rồi nhấn Enter
      if ($freshPrompt) {
        try { $freshPrompt.SetFocus() } catch { }
        Click-Element $freshPrompt $false | Out-Null
        Start-Sleep -Milliseconds 200
      }
      [GeminiWin32]::SendEnter()
    } else {
      # Cách 4: Nhấn Ctrl+Enter + click lại nút mũi tên nếu vẫn hiện
      if ($freshPrompt) {
        try { $freshPrompt.SetFocus() } catch { }
        Start-Sleep -Milliseconds 150
      }
      [GeminiWin32]::SendCtrlEnter()
      Start-Sleep -Milliseconds 300
      $allRetry = Get-AllDescendants $root
      $btnRetry = Find-SendButton $allRetry (Find-PromptInput $allRetry)
      if ($btnRetry -and $btnRetry.Current.IsEnabled) {
        Invoke-ElementPattern $btnRetry | Out-Null
        Click-Element $btnRetry $false | Out-Null
      }
    }

    # Xác minh lệnh đã thực sự được gửi đi (nút Stop xuất hiện hoặc nút Send đã biến mất/tắt)
    Start-Sleep -Milliseconds 1200
    $allVerify = Get-AllDescendants $root
    if (Test-GeminiGenerating $allVerify) {
      return $true
    }
    $verifyPrompt = Find-PromptInput $allVerify
    $verifySend = Find-SendButton $allVerify $verifyPrompt
    if (-not $verifySend -or -not $verifySend.Current.IsEnabled) {
      return $true
    }
  }
  return $false
}

function Hover-Element($el) {
  if (-not $el) { return $false }
  $rect = $el.Current.BoundingRectangle
  if ($rect -and $rect.Width -gt 0 -and $rect.Height -gt 0 -and -not [double]::IsInfinity($rect.X)) {
    $cx = [int]([Math]::Round($rect.X + ($rect.Width / 2.0)))
    $cy = [int]([Math]::Round($rect.Y + ($rect.Height / 2.0)))
    [GeminiWin32]::SetCursorPos($cx, $cy)
    return $true
  }
  return $false
}

function Focus-GeminiWindow($winInfo) {
  if (-not $winInfo) { return }
  $hwnd = [IntPtr]$winInfo.Hwnd
  [GeminiWin32]::ShowWindow($hwnd, [GeminiWin32]::SW_RESTORE) | Out-Null
  $fg = [GeminiWin32]::GetForegroundWindow()
  $curTid = [GeminiWin32]::GetCurrentThreadId()
  $fgTid = [uint32]0
  $tgtTid = [uint32]0
  if ($fg -ne [IntPtr]::Zero) { [GeminiWin32]::GetWindowThreadProcessId($fg, [ref]$fgTid) | Out-Null }
  [GeminiWin32]::GetWindowThreadProcessId($hwnd, [ref]$tgtTid) | Out-Null
  $a1 = ($fgTid -ne 0 -and $fgTid -ne $curTid)
  $a2 = ($tgtTid -ne 0 -and $tgtTid -ne $curTid)
  if ($a1) { [GeminiWin32]::AttachThreadInput($curTid, $fgTid, $true) | Out-Null }
  if ($a2) { [GeminiWin32]::AttachThreadInput($curTid, $tgtTid, $true) | Out-Null }
  try {
    [GeminiWin32]::BringWindowToTop($hwnd) | Out-Null
    [GeminiWin32]::SetForegroundWindow($hwnd) | Out-Null
  } finally {
    if ($a2) { [GeminiWin32]::AttachThreadInput($curTid, $tgtTid, $false) | Out-Null }
    if ($a1) { [GeminiWin32]::AttachThreadInput($curTid, $fgTid, $false) | Out-Null }
  }
  Start-Sleep -Milliseconds 350
}

function Inspect-GeminiStatus([string]$lnkPath, [string]$exePathResolved, [string]$dlDir) {
  $win = Find-GeminiMainWindow
  if (-not $win) {
    $anyProc = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -eq 'Gemini' } | Select-Object -First 1
    if (-not $anyProc) {
      return [PSCustomObject]@{
        state = 'NOT_RUNNING'
        shortcutPath = $lnkPath
        executablePath = $exePathResolved
        downloadsDir = $dlDir
        hasPromptInput = $false
        message = 'Gemini Desktop App is not running. Run start-gemini-app.bat or call su_gemini_app_launch.'
      }
    }
    return [PSCustomObject]@{
      state = 'NOT_RUNNING'
      shortcutPath = $lnkPath
      executablePath = $exePathResolved
      processId = $anyProc.Id
      downloadsDir = $dlDir
      hasPromptInput = $false
      message = 'Gemini Desktop App process is running in background without an active window. Call su_gemini_app_launch to open it.'
    }
  }

  $root = Get-UiaRoot $win
  $all = Get-AllDescendants $root
  $hasWebArea = $false
  $hasSignIn = $false
  for ($i = 0; $i -lt $all.Count; $i++) {
    $el = $all.Item($i)
    if ($el.Current.AutomationId -eq 'RootWebArea') { $hasWebArea = $true }
    $nm = $el.Current.Name
    if ($nm -match '^(Sign in|Đăng nhập)$') { $hasSignIn = $true }
  }

  if (-not $hasWebArea) {
    return [PSCustomObject]@{
      state = 'ACCESSIBILITY_OFF'
      shortcutPath = $lnkPath
      executablePath = $exePathResolved
      processId = $win.ProcessId
      windowTitle = $win.Title
      downloadsDir = $dlDir
      hasPromptInput = $false
      message = 'Gemini Desktop App is running without renderer accessibility enabled. Run start-gemini-app.bat or call su_gemini_app_launch with restart_if_needed=true.'
    }
  }

  if ($hasSignIn) {
    return [PSCustomObject]@{
      state = 'AUTH_REQUIRED'
      shortcutPath = $lnkPath
      executablePath = $exePathResolved
      processId = $win.ProcessId
      windowTitle = $win.Title
      downloadsDir = $dlDir
      hasPromptInput = $false
      message = 'Gemini Desktop App requires Google sign-in. Please sign in directly inside the Gemini app window.'
    }
  }

  $prompt = Find-PromptInput $all
  if (-not $prompt) {
    return [PSCustomObject]@{
      state = 'DISCONNECTED'
      shortcutPath = $lnkPath
      executablePath = $exePathResolved
      processId = $win.ProcessId
      windowTitle = $win.Title
      downloadsDir = $dlDir
      hasPromptInput = $false
      message = 'Gemini Desktop App window is open, but the prompt input box was not found.'
    }
  }

  return [PSCustomObject]@{
    state = 'READY'
    shortcutPath = $lnkPath
    executablePath = $exePathResolved
    processId = $win.ProcessId
    windowTitle = $win.Title
    downloadsDir = $dlDir
    hasPromptInput = $true
    message = 'Gemini Desktop App is ready for perspective rendering.'
  }
}

function Launch-GeminiAccessible([string]$lnkPath, [string]$exePathResolved, [string]$dlDir, [bool]$restart) {
  if (-not $exePathResolved) {
    throw "Gemini Desktop executable not found from shortcut '$lnkPath' or default LocalAppData path."
  }

  $current = Inspect-GeminiStatus $lnkPath $exePathResolved $dlDir
  if ($current.state -eq 'READY') {
    Focus-GeminiWindow (Find-GeminiMainWindow)
    return $current
  }

  if ($restart -or $current.state -eq 'ACCESSIBILITY_OFF') {
    Get-Process -ErrorAction SilentlyContinue |
      Where-Object { $_.ProcessName -in @('Gemini', 'GeminiAppLauncher') } |
      Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
  }

  # Launch in interactive desktop session with renderer accessibility enabled
  Start-Process -FilePath $exePathResolved -ArgumentList '--force-renderer-accessibility' | Out-Null

  $deadline = (Get-Date).AddSeconds(20)
  while ((Get-Date) -lt $deadline) {
    Start-Sleep -Milliseconds 1200
    $st = Inspect-GeminiStatus $lnkPath $exePathResolved $dlDir
    if ($st.state -eq 'READY' -or $st.state -eq 'AUTH_REQUIRED') {
      return $st
    }
  }

  return (Inspect-GeminiStatus $lnkPath $exePathResolved $dlDir)
}

function Set-ClipboardFilePaths([string]$filePath) {
  $col = New-Object System.Collections.Specialized.StringCollection
  $col.Add($filePath) | Out-Null
  [System.Windows.Forms.Clipboard]::SetFileDropList($col)
}

function Paste-ImageIntoComposer([string]$filePath) {
  if (-not (Test-Path -LiteralPath $filePath)) {
    throw "Reference image not found: $filePath"
  }
  try {
    Set-ClipboardFilePaths $filePath
  } catch {
    $img = [System.Drawing.Image]::FromFile($filePath)
    try {
      [System.Windows.Forms.Clipboard]::SetImage($img)
    } finally {
      $img.Dispose()
    }
  }
  Start-Sleep -Milliseconds 250
  [GeminiWin32]::SendCtrlV()
  Start-Sleep -Milliseconds 1800
}

function Snapshot-DownloadFiles([string]$dlDir) {
  $map = @{}
  if (-not (Test-Path -LiteralPath $dlDir)) { return $map }
  Get-ChildItem -LiteralPath $dlDir -File -ErrorAction SilentlyContinue | ForEach-Object {
    $map[$_.FullName] = $_.LastWriteTimeUtc.Ticks
  }
  return $map
}

function Wait-ForNewDownloadedImage([string]$dlDir, [hashtable]$beforeMap, [int]$timeoutSec = 30) {
  $deadline = (Get-Date).AddSeconds($timeoutSec)
  $validExts = @('.png', '.jpg', '.jpeg', '.webp')

  while ((Get-Date) -lt $deadline) {
    $candidates = Get-ChildItem -LiteralPath $dlDir -File -ErrorAction SilentlyContinue |
      Where-Object {
        $ext = $_.Extension.ToLowerInvariant()
        ($validExts -contains $ext) -and
        (-not $beforeMap.ContainsKey($_.FullName) -or $beforeMap[$_.FullName] -ne $_.LastWriteTimeUtc.Ticks)
      } |
      Sort-Object LastWriteTimeUtc -Descending

    foreach ($cand in $candidates) {
      $size1 = $cand.Length
      if ($size1 -lt 10240) { continue }
      Start-Sleep -Milliseconds 700
      $cand.Refresh()
      if ($cand.Length -eq $size1 -and $cand.Length -ge 10240) {
        return $cand.FullName
      }
    }
    Start-Sleep -Milliseconds 700
  }
  return $null
}

$resolvedDownloads = if ($DownloadsDir) { $DownloadsDir } else { Join-Path $env:USERPROFILE 'Downloads' }
$resolvedExe = Resolve-GeminiExecutable $ShortcutPath $ExePath

try {
  switch ($Action) {
    'status' {
      $st = Inspect-GeminiStatus $ShortcutPath $resolvedExe $resolvedDownloads
      Emit-Json $st
    }

    'launch' {
      $st = Launch-GeminiAccessible $ShortcutPath $resolvedExe $resolvedDownloads ([bool]$RestartIfNeeded)
      Emit-Json $st
    }

    'new_chat' {
      $st = Inspect-GeminiStatus $ShortcutPath $resolvedExe $resolvedDownloads
      if ($st.state -ne 'READY') {
        $st = Launch-GeminiAccessible $ShortcutPath $resolvedExe $resolvedDownloads $true
      }
      if ($st.state -ne 'READY') {
        throw $st.message
      }
      $win = Find-GeminiMainWindow
      Focus-GeminiWindow $win
      $root = Get-UiaRoot $win
      $all = Get-AllDescendants $root
      $newChatEl = Find-ElementByNamePattern $all @('Hyperlink', 'Button') '^(New chat|Gemini - new chat|Cuộc trò chuyện mới)$'
      if ($newChatEl) {
        Click-Element $newChatEl | Out-Null
        Start-Sleep -Milliseconds 1200
      } else {
        [GeminiWin32]::SendCtrlShiftO()
        Start-Sleep -Milliseconds 1200
      }
      Emit-Json ([PSCustomObject]@{ ok = $true; message = 'Opened a new Gemini chat.' })
    }

    'render_image' {
      if (-not $PayloadFile -or -not (Test-Path -LiteralPath $PayloadFile)) {
        throw "PayloadFile is required for render_image action."
      }
      $payload = Get-Content -LiteralPath $PayloadFile -Raw -Encoding UTF8 | ConvertFrom-Json
      $promptText = [string]$payload.prompt
      $imagePaths = @($payload.imagePaths)
      $outputPath = [string]$payload.outputPath
      $newChat = [bool]$payload.newChat
      $timeoutMs = if ($payload.timeoutMs) { [int]$payload.timeoutMs } else { 180000 }

      $st = Inspect-GeminiStatus $ShortcutPath $resolvedExe $resolvedDownloads
      if ($st.state -ne 'READY') {
        $st = Launch-GeminiAccessible $ShortcutPath $resolvedExe $resolvedDownloads $true
      }
      if ($st.state -ne 'READY') {
        throw $st.message
      }

      $win = Find-GeminiMainWindow
      Focus-GeminiWindow $win
      $root = Get-UiaRoot $win

      if ($newChat) {
        $allBeforeNav = Get-AllDescendants $root
        $newChatEl = Find-ElementByNamePattern $allBeforeNav @('Hyperlink', 'Button') '^(New chat|Gemini - new chat|Cuộc trò chuyện mới)$'
        if ($newChatEl) {
          Click-Element $newChatEl | Out-Null
          Start-Sleep -Milliseconds 1500
        }
      }

      $all = Get-AllDescendants $root
      $promptBox = Find-PromptInput $all
      if (-not $promptBox) {
        throw "Could not find Gemini prompt input box."
      }

      $beforeDownloads = Snapshot-DownloadFiles $resolvedDownloads
      $beforeDlButtons = (Find-AllElementsByNamePattern $all @('Button') 'Download full size|Tải xuống kích thước đầy đủ|Download image|Tải ảnh xuống').Count
      $beforeLargeImgs = (Find-LargeContentImages $all).Count

      # Focus prompt box and paste reference images
      try { $promptBox.SetFocus() } catch { }
      Click-Element $promptBox | Out-Null
      Start-Sleep -Milliseconds 350

      foreach ($imgPath in $imagePaths) {
        if ($imgPath) {
          Paste-ImageIntoComposer ([string]$imgPath)
        }
      }

      # Re-fetch prompt box because attached image chips shift the composer coordinates
      $allAfterImgs = Get-AllDescendants $root
      $freshPromptBox = Find-PromptInput $allAfterImgs
      if ($freshPromptBox) { $promptBox = $freshPromptBox }

      # Paste prompt text cleanly via Unicode clipboard
      Focus-GeminiWindow $win
      try { $promptBox.SetFocus() } catch { }
      Click-Element $promptBox | Out-Null
      Start-Sleep -Milliseconds 250
      [System.Windows.Forms.Clipboard]::SetText($promptText)
      Start-Sleep -Milliseconds 200
      [GeminiWin32]::SendCtrlV()
      Start-Sleep -Milliseconds 700

      # Wait for upload completion, activate the Send arrow button, and verify submission
      $submitted = Submit-GeminiComposer $win $root 15
      if (-not $submitted) {
        throw "Đã dán ảnh và prompt vào Gemini Desktop App nhưng không kích hoạt được nút gửi (mũi tên)."
      }

      # Poll for generated image + Download full size button
      $deadline = (Get-Date).AddMilliseconds($timeoutMs)
      $downloadedFile = $null

      while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 2
        $allNow = Get-AllDescendants $root

        $dlButtons = Find-AllElementsByNamePattern $allNow @('Button') 'Download full size|Tải xuống kích thước đầy đủ|Download image|Tải ảnh xuống'
        if ($dlButtons.Count -gt $beforeDlButtons) {
          $targetBtn = $dlButtons[$dlButtons.Count - 1]
          Focus-GeminiWindow $win
          Click-Element $targetBtn | Out-Null
          $downloadedFile = Wait-ForNewDownloadedImage $resolvedDownloads $beforeDownloads 30
          if ($downloadedFile) { break }
        }

        # Some Gemini layouts reveal the Download button only when hovering over the generated image
        $largeImgs = Find-LargeContentImages $allNow
        if ($largeImgs.Count -gt $beforeLargeImgs) {
          $latestImg = $largeImgs[$largeImgs.Count - 1]
          Focus-GeminiWindow $win
          Hover-Element $latestImg | Out-Null
          Start-Sleep -Milliseconds 600
          $allHover = Get-AllDescendants $root
          $dlHover = Find-AllElementsByNamePattern $allHover @('Button') 'Download full size|Tải xuống kích thước đầy đủ|Download image|Tải ảnh xuống'
          if ($dlHover.Count -gt $beforeDlButtons) {
            $targetBtn = $dlHover[$dlHover.Count - 1]
            Click-Element $targetBtn | Out-Null
            $downloadedFile = Wait-ForNewDownloadedImage $resolvedDownloads $beforeDownloads 30
            if ($downloadedFile) { break }
          }
        }
      }

      if (-not $downloadedFile) {
        throw "Timed out waiting for Gemini Desktop App to generate and download the rendered image after ${timeoutMs}ms."
      }

      $outParent = Split-Path -Parent $outputPath
      if ($outParent -and -not (Test-Path -LiteralPath $outParent)) {
        New-Item -ItemType Directory -Force -Path $outParent | Out-Null
      }
      Copy-Item -LiteralPath $downloadedFile -Destination $outputPath -Force
      $bytes = (Get-Item -LiteralPath $outputPath).Length

      Emit-Json ([PSCustomObject]@{
        ok = $true
        outputPath = $outputPath
        downloadedFile = $downloadedFile
        bytes = $bytes
      })
    }
  }
} catch {
  Emit-Json ([PSCustomObject]@{
    ok = $false
    error = $_.Exception.Message
  })
  exit 1
}
