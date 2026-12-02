$ErrorActionPreference = 'Stop'
$taskName = 'PhuDongAI MCP SketchUp Auto Commit'
$task = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($task) {
    Stop-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    Write-Output "Removed '$taskName'."
} else {
    Write-Output "Task '$taskName' is not installed."
}
