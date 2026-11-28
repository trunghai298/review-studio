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

# LÀM VIDEO: gõ số job trên bảng, Claude làm từ đầu đến cuối. Cứ để Chrome mở, đừng bấm vào Chrome khi Claude đang làm.
$job = (Read-Host "Số job trên bảng (ví dụ 12)") -replace '\D', ''
if (-not $job) { Write-Host "Chưa nhập số job."; Read-Host "Bấm Enter để đóng"; exit 1 }
Write-Host "Claude bắt đầu làm job #$job. Khi xong, bảng công việc sẽ ghi 'Ready for review'." -ForegroundColor Cyan
$model = (Get-Content 'config\board.json' -Raw -Encoding UTF8 | ConvertFrom-Json).model; if (-not $model) { $model = 'sonnet' }
claude --chrome --model $model "make job #$job"
