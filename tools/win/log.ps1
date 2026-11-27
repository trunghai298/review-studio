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

$log = Join-Path $Root ('logs\runner-' + (Get-Date -Format 'yyyy-MM-dd') + '.log')
if (Test-Path $log) { Start-Process notepad.exe $log } else { Write-Host "Hôm nay chưa có job nào chạy tự động."; Read-Host "Bấm Enter để đóng" }
