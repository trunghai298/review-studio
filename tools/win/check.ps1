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

# KIỂM TRA: dòng màu đỏ = việc cần làm (có hướng dẫn ngay bên dưới).
$script:Fail = $false
Write-Host "== Kiểm tra máy ==" -ForegroundColor White
foreach ($c in 'node', 'ffmpeg', 'git') { if (Has $c) { Ok $c } else { Bad "$c chưa có" "Nhấp đúp 1-Cai-dat.bat" } }
if (Whisper) { Ok "whisper" } else { Bad "whisper chưa có" "Nhấp đúp 1-Cai-dat.bat" }
if (Test-Path 'node_modules') { Ok "phần mềm dự án" } else { Bad "chưa cài phần mềm dự án" "Nhấp đúp 1-Cai-dat.bat" }
$pyOk = $false; if (Test-Path $Py) { & $Py -c "import numpy, PIL" 2>$null; $pyOk = ($LASTEXITCODE -eq 0) }
if ($pyOk) { Ok "Python" } else { Bad "Python chưa sẵn sàng" "Nhấp đúp 1-Cai-dat.bat" }
if (Test-Path 'models\ggml-large-v3-q5_0.bin') { Ok "mô hình giọng nói" } else { Bad "thiếu mô hình giọng nói" "Nhấp đúp 1-Cai-dat.bat" }
if (Test-Path 'config\me.json') { Ok ("tên: " + (Get-Content 'config\me.json' -Raw -Encoding UTF8 | ConvertFrom-Json).name) } else { Bad "chưa có tên" "Nhấp đúp 1-Cai-dat.bat" }
if (Chrome) { Ok "Google Chrome" } else { Bad "chưa có Google Chrome" "Nhấp đúp 1-Cai-dat.bat" }
if (-not (Has claude)) { Bad "chưa có Claude Code" "Nhấp đúp 1-Cai-dat.bat" } else {
  Write-Host "  (đang hỏi Claude, chờ khoảng 20 giây...)"
  $r1 = ($null | claude -p --model haiku "Reply with only the word READY" 2>&1) -join "`n"
  if ($r1 -match 'READY') { Ok "Claude đã đăng nhập" } else { Bad "Claude chưa đăng nhập" "Nhấp đúp 1-Cai-dat.bat lại và làm Bước 2 (đăng nhập Claude)" }
  if ($r1 -match 'not been trusted') { Bad "Claude chưa được phép làm việc trong thư mục này" "Nhấp đúp 3-Lam-video.bat, chọn Yes khi được hỏi trust this folder, gõ /exit" }
  $sheet = (Get-Content 'config\board.json' -Raw -Encoding UTF8 | ConvertFrom-Json).spreadsheet_id
  $r2 = ($null | claude -p --model haiku "Using the Google Sheets tools, get the title of spreadsheet $sheet. Reply with only the title, or NOACCESS if you cannot." 2>&1) -join "`n"
  if ($r2 -match 'Review Jobs') { Ok "đọc được bảng công việc" } else { Bad "chưa đọc được bảng công việc" "HƯỚNG DẪN Bước 4 (kết nối Google Drive + Sheets) và Bước 5 (mở thư mục Review Jobs)" }
  $r3 = ($null | claude -p --chrome --model haiku "Use the Claude in Chrome tools to list the open browser tabs. Reply with only CHROME_OK if that worked, or NOCHROME." 2>&1) -join "`n"
  if ($r3 -match 'CHROME_OK') { Ok "Claude điều khiển được Chrome" } else { Bad "Claude chưa điều khiển được Chrome" "HƯỚNG DẪN Bước 3 (tiện ích Claude trong Chrome), rồi mở Chrome" }
}
if (-not $script:Fail) {
  Write-Host "`nTẤT CẢ ĐỀU SẴN SÀNG." -ForegroundColor Green
  $a = Read-Host "Thử làm 1 video mẫu (khoảng 2 phút, không tốn tín dụng)? Gõ y rồi Enter"
  if ($a -eq 'y') {
    Write-Host "(đang làm video mẫu...)"
    & $Py tools\render.py sample-justdun-z12 | Out-Null
    if (Test-Path 'out\sample-justdun-z12.mp4') { Ok "Video mẫu: out\sample-justdun-z12.mp4"; Start-Process (Join-Path $Root 'out\sample-justdun-z12.mp4') }
  }
} else { Write-Host "`nCòn việc cần làm ở các dòng đỏ phía trên." -ForegroundColor Red }
Read-Host "Bấm Enter để đóng"
