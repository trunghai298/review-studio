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

# LÀM VIDEO: chọn 1 (Claude làm cả job) hoặc 2 (hoàn tất job Muse đã làm clip), gõ số job trên bảng. Cứ để Chrome mở, đừng bấm vào Chrome khi Claude đang làm.
Write-Host "  1 = Làm cả job (Claude làm từ đầu đến cuối)"
Write-Host "  2 = Hoàn tất job Muse đã làm clip (Status trên bảng = Clips ready)"
$mode = Read-Host "Chọn 1 hoặc 2 rồi Enter (Enter = 1)"
$job = (Read-Host "Số job trên bảng (ví dụ 12)") -replace '\D', ''
if (-not $job) { Write-Host "Chưa nhập số job."; Read-Host "Bấm Enter để đóng"; exit 1 }
$model = (Get-Content 'config\board.json' -Raw -Encoding UTF8 | ConvertFrom-Json).model; if (-not $model) { $model = 'sonnet' }
if ($mode.Trim() -eq '2') {
  Write-Host "Claude lấy clip Muse đã tải lên Drive, kiểm tra lời, dựng video và tải lên Drive. Cứ để Chrome mở. Khi xong, bảng ghi 'Ready for review'." -ForegroundColor Cyan
  claude --chrome --model $model "finish job #$job"
} else {
  Write-Host "Claude bắt đầu làm job #$job. Khi xong, bảng công việc sẽ ghi 'Ready for review'." -ForegroundColor Cyan
  claude --chrome --model $model "make job #$job"
}
