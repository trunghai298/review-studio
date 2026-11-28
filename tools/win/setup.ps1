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

# CÀI ĐẶT (chạy 1 lần trên mỗi máy Windows). Có thể hiện cửa sổ "Bạn có cho phép...": bấm Yes.
B "Bắt đầu cài đặt Review Studio (khoảng 10-20 phút, cần mạng internet)"
if (-not (Has winget)) { Bad "Máy chưa có winget" "Mở Microsoft Store, cài 'App Installer', rồi chạy lại 1-Cai-dat.bat"; Read-Host "Bấm Enter để đóng"; exit 1 }

B "Cài các công cụ: Git, Node.js, Python, ffmpeg, Google Chrome, Visual C++ (cần cho Whisper)"
function Has-Py312 { if (-not (Has py)) { return $false }; py -3.12 -c "pass" 2>$null; return ($LASTEXITCODE -eq 0) }
function Has-VCRedist { $k = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64' -ErrorAction SilentlyContinue; return [bool]($k -and $k.Installed -eq 1) }
# Only install what is missing: a tool already on the computer (e.g. Chrome) is left exactly as it is.
$tools = @(
  @{ id = 'Git.Git';                      name = 'Git';         ok = { Has git } },
  @{ id = 'OpenJS.NodeJS.LTS';            name = 'Node.js';     ok = { Has node } },
  @{ id = 'Python.Python.3.12';           name = 'Python 3.12'; ok = { Has-Py312 } },
  @{ id = 'Gyan.FFmpeg';                  name = 'ffmpeg';      ok = { Has ffmpeg } },
  @{ id = 'Google.Chrome';                name = 'Chrome';      ok = { [bool](Chrome) } },
  @{ id = 'Microsoft.VCRedist.2015+.x64'; name = 'Visual C++';  ok = { Has-VCRedist } }
)
foreach ($t in $tools) {
  if (& $t.ok) { Write-Host "  - $($t.name): đã có, bỏ qua" -ForegroundColor DarkGray; continue }
  Write-Host "  - $($t.name): đang cài..."
  winget install --id $t.id -e --silent --accept-source-agreements --accept-package-agreements | Out-Null
  Refresh-Path
}
Refresh-Path
foreach ($c in 'git', 'node', 'npm', 'ffmpeg', 'py') { if (Has $c) { Ok $c } else { Bad "$c chưa cài được" "Khởi động lại máy rồi chạy lại 1-Cai-dat.bat" } }

if (-not (Whisper)) {
  B "Tải Whisper (nhận giọng nói)"
  $zip = Join-Path $env:TEMP 'whisper-bin-x64.zip'
  # pinned: whisper.cpp's "latest" release (v1.9.6) has no Windows files; the numbered builds do
  curl.exe -L --progress-bar -o $zip 'https://github.com/ggml-org/whisper.cpp/releases/download/b5907/whisper-bin-x64.zip'
  Expand-Archive -Path $zip -DestinationPath (Join-Path $Root 'bin\whisper') -Force
  Remove-Item $zip -ErrorAction SilentlyContinue
}
if (Whisper) { Ok "Whisper" } else { Bad "Whisper chưa tải được" "Kiểm tra mạng rồi chạy lại 1-Cai-dat.bat" }

if (-not (Has claude)) {
  B "Cài Claude Code"
  Invoke-RestMethod https://claude.ai/install.ps1 | Invoke-Expression
  Refresh-Path
}
if (Has claude) { Ok "Claude Code" } else { Bad "Claude Code chưa cài được" "Chạy lại 1-Cai-dat.bat" }

B "Cài phần mềm của dự án (npm install)"
npm.cmd install --no-fund --no-audit
if (Test-Path 'node_modules') { Ok "Phần mềm dự án" }

B "Chuẩn bị Python"
if (-not (Test-Path $Py)) { py -3.12 -m venv .venv }
& $Py -m pip install -q -r requirements.txt
& $Py -c "import numpy, PIL" ; if ($LASTEXITCODE -eq 0) { Ok "Python" } else { Bad "Python chưa sẵn sàng" "Chạy lại 1-Cai-dat.bat" }

$model = Join-Path $Root 'models\ggml-large-v3-q5_0.bin'
if (-not (Test-Path $model)) {
  B "Tải mô hình nhận giọng nói (khoảng 1 GB, chờ vài phút)"
  New-Item -ItemType Directory -Force -Path (Join-Path $Root 'models') | Out-Null
  curl.exe -L --progress-bar -o $model 'https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-q5_0.bin'
}
if (Test-Path $model) { Ok "Mô hình giọng nói" }

$me = Join-Path $Root 'config\me.json'
if (-not (Test-Path $me)) {
  B "Tên của bạn (để ghi vào cột Owner trên bảng công việc)"
  $name = Read-Host "Nhập tên rồi bấm Enter (ví dụ: Lan)"
  [IO.File]::WriteAllText($me, (@{ name = $name } | ConvertTo-Json -Compress), (New-Object Text.UTF8Encoding $false))
}
Ok ("Tên: " + (Get-Content $me -Raw -Encoding UTF8 | ConvertFrom-Json).name)

B "XONG phần tự động. Bây giờ ĐĂNG NHẬP CLAUDE (Bước 2 trong HƯỚNG DẪN):"
Write-Host "  1. Claude sẽ mở ngay trong cửa sổ này. Chọn đăng nhập bằng tài khoản Claude (Claude account with subscription)."
Write-Host "  2. Trình duyệt mở ra: đăng nhập, bấm Authorize / Cho phép, rồi quay lại cửa sổ này."
Write-Host "  3. Khi được hỏi có tin tưởng thư mục này không (trust this folder): chọn Yes."
Write-Host "  4. Khi thấy ô gõ chữ của Claude: gõ /exit rồi Enter."
Read-Host "Bấm Enter để mở Claude"
claude
B "Tiếp theo: làm Bước 3, 4, 5 trong HƯỚNG DẪN (đang mở), rồi nhấp đúp 2-Kiem-tra.bat"
Start-Process notepad.exe (Join-Path $Root 'HUONG-DAN.md')
Read-Host "Bấm Enter để đóng cửa sổ này"
