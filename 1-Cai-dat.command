#!/bin/zsh
# CÀI ĐẶT (chạy 1 lần trên mỗi máy). Nhấp đúp để chạy. Có thể hỏi mật khẩu máy Mac: gõ mật khẩu rồi Enter (chữ không hiện ra, vẫn bình thường).
cd "${0:A:h}"
b() { print -P "\n%F{cyan}%B==> $1%b%f"; }
ok() { print -P "%F{green}✓ $1%f"; }
bad() { print -P "%F{red}✗ $1%f"; }
b "Bắt đầu cài đặt Review Studio (khoảng 10-20 phút, cần mạng internet)"

if ! command -v brew >/dev/null && [ ! -x /opt/homebrew/bin/brew ] && [ ! -x /usr/local/bin/brew ]; then
  b "Cài Homebrew (trình cài phần mềm). Máy sẽ hỏi mật khẩu Mac của bạn."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)" || { bad "Không cài được Homebrew. Chụp màn hình gửi cho quản lý."; read -k1; exit 1; }
fi
[ -x /opt/homebrew/bin/brew ] && eval "$(/opt/homebrew/bin/brew shellenv)"
[ -x /usr/local/bin/brew ] && eval "$(/usr/local/bin/brew shellenv)"
grep -q 'brew shellenv' ~/.zprofile 2>/dev/null || echo 'eval "$($(command -v brew || echo /opt/homebrew/bin/brew) shellenv)"' >> ~/.zprofile
ok "Homebrew"

b "Cài các công cụ: Node.js, ffmpeg, Whisper, Python"
brew install node ffmpeg whisper-cpp python@3.12 && ok "Công cụ đã cài"
[ -d "/Applications/Google Chrome.app" ] || { b "Cài Google Chrome"; brew install --cask google-chrome; }
ok "Google Chrome"

if ! command -v claude >/dev/null && [ ! -x "$HOME/.local/bin/claude" ]; then
  b "Cài Claude Code"
  curl -fsSL https://claude.ai/install.sh | bash
fi
export PATH="$HOME/.local/bin:$PATH"
grep -q '.local/bin' ~/.zprofile 2>/dev/null || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zprofile
ok "Claude Code"

b "Cài phần mềm của dự án (npm install)"
npm install --no-fund --no-audit && ok "Phần mềm dự án"

b "Chuẩn bị Python"
python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt && ok "Python"

if [ ! -f models/ggml-large-v3-q5_0.bin ]; then
  b "Tải mô hình nhận giọng nói (khoảng 1 GB, chờ vài phút)"
  mkdir -p models && curl -L --progress-bar -o models/ggml-large-v3-q5_0.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-q5_0.bin
fi
ok "Mô hình giọng nói"

if [ ! -f config/me.json ]; then
  b "Tên của bạn (để ghi vào cột Owner trên bảng công việc)"
  read "NAME?Nhập tên rồi bấm Enter (ví dụ: Lan): "
  print "{\"name\": \"$NAME\"}" > config/me.json
fi
ok "Tên: $(python3 -c "import json;print(json.load(open('config/me.json'))['name'])")"

chmod +x *.command tools/*.sh
b "XONG phần tự động. Bây giờ ĐĂNG NHẬP CLAUDE (Bước 2 trong HƯỚNG DẪN):"
print "  1. Claude sẽ mở ngay trong cửa sổ này. Chọn đăng nhập bằng tài khoản Claude (Claude account with subscription)."
print "  2. Trình duyệt mở ra: đăng nhập, bấm Authorize / Cho phép, rồi quay lại cửa sổ này."
print "  3. Khi được hỏi có tin tưởng thư mục này không (trust this folder): chọn Yes."
print "  4. Khi thấy ô gõ chữ của Claude: gõ /exit rồi Enter."
read -k1 "?Bấm phím bất kỳ để mở Claude."
claude
b "Tiếp theo: làm Bước 3, 4, 5 trong HƯỚNG DẪN (đang mở), rồi nhấp đúp 2-Kiem-tra.command"
open -e HUONG-DAN.md
read -k1 "?Bấm phím bất kỳ để đóng cửa sổ này."
