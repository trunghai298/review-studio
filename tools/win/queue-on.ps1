$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Root
function B($t)   { Write-Host "`n==> $t" -ForegroundColor Cyan }
function Ok($t)  { Write-Host "✓ $t" -ForegroundColor Green }
function Bad($t, $fix) { Write-Host "✗ $t" -ForegroundColor Red; if ($fix) { Write-Host "    → $fix" -ForegroundColor Yellow }; $script:Fail = $true }
function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') + ";$env:USERPROFILE\.local\bin"
}
function Has($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Whisper { Get-ChildItem -Path (Join-Path $Root 'bin') -Recurse -Filter 'whisper-cli.exe' -ErrorAction SilentlyContinue | Select-Object -First 1 }
function Chrome { @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1 }
$Py = Join-Path $Root '.venv\Scripts\python.exe'
Refresh-Path

# BẬT CHẠY TỰ ĐỘNG: cứ 10 phút máy tự xem bảng; job nào có Status = Queued thì tự làm.
$pyw = Join-Path $Root '.venv\Scripts\pythonw.exe'
$act = New-ScheduledTaskAction -Execute $pyw -Argument ('"' + (Join-Path $Root 'tools\run_queue.py') + '"') -WorkingDirectory $Root
$trig = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes 10) -RepetitionDuration (New-TimeSpan -Days 3650)
$set = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 2)
Register-ScheduledTask -TaskName 'ReviewStudioRunner' -Action $act -Trigger $trig -Settings $set -Force | Out-Null
if (Get-ScheduledTask -TaskName 'ReviewStudioRunner' -ErrorAction SilentlyContinue) { Ok "Đã bật. Máy sẽ tự làm các job 'Queued' mỗi 10 phút." } else { Bad "Chưa bật được" "Chụp màn hình gửi quản lý" }
Write-Host "Lưu ý: để máy luôn bật (không ngủ) khi cắm sạc, Chrome luôn mở. Tắt: nhấp đúp 5-Tat-chay-tu-dong.bat"
Read-Host "Bấm Enter để đóng"
