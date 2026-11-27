#!/bin/zsh
# KIỂM TRA: xem máy đã sẵn sàng chưa. Nhấp đúp. Dòng màu đỏ = việc cần làm (có hướng dẫn ngay bên dưới).
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
ok() { print -P "%F{green}✓ $1%f"; }
bad() { print -P "%F{red}✗ $1%f"; print -P "    %F{yellow}→ $2%f"; FAIL=1; }
FAIL=0
print -P "%B== Kiểm tra máy ==%b"
for t in node ffmpeg whisper-cli; do command -v $t >/dev/null && ok "$t" || bad "$t chưa có" "Nhấp đúp 1-Cai-dat.command"; done
[ -d node_modules ] && ok "phần mềm dự án" || bad "chưa cài phần mềm dự án" "Nhấp đúp 1-Cai-dat.command"
.venv/bin/python -c "import numpy" 2>/dev/null && ok "Python" || bad "Python chưa sẵn sàng" "Nhấp đúp 1-Cai-dat.command"
[ -f models/ggml-large-v3-q5_0.bin ] && ok "mô hình giọng nói" || bad "thiếu mô hình giọng nói" "Nhấp đúp 1-Cai-dat.command"
[ -f config/me.json ] && ok "tên: $(python3 -c "import json;print(json.load(open('config/me.json'))['name'])")" || bad "chưa có tên" "Nhấp đúp 1-Cai-dat.command"
[ -d "/Applications/Google Chrome.app" ] && ok "Google Chrome" || bad "chưa có Google Chrome" "Nhấp đúp 1-Cai-dat.command"
if ! command -v claude >/dev/null; then bad "chưa có Claude Code" "Nhấp đúp 1-Cai-dat.command"; else
  print "  (đang hỏi Claude, chờ khoảng 20 giây...)"
  R1=$(claude -p --model haiku "Reply with only the word READY" < /dev/null 2>&1)
  [[ "$R1" == *READY* ]] && ok "Claude đã đăng nhập" || bad "Claude chưa đăng nhập" "Nhấp đúp 1-Cai-dat.command lại và làm Bước 2 (đăng nhập Claude)"
  [[ "$R1" == *"not been trusted"* ]] && bad "Claude chưa được phép làm việc trong thư mục này" "Nhấp đúp 3-Lam-video.command, chọn Yes khi được hỏi trust this folder, gõ /exit"
  SHEET=$(python3 -c "import json;print(json.load(open('config/board.json'))['spreadsheet_id'])")
  R2=$(claude -p --model haiku "Using the Google Sheets tools, get the title of spreadsheet $SHEET. Reply with only the title, or NOACCESS if you cannot." < /dev/null 2>&1 | tail -1)
  [[ "$R2" == *"Review Jobs"* ]] && ok "đọc được bảng công việc" || bad "chưa đọc được bảng công việc ($R2)" "HƯỚNG DẪN Bước 4 (kết nối Google Drive + Sheets) và Bước 5 (mở thư mục Review Jobs được chia sẻ)"
  R3=$(claude -p --chrome --model haiku "Use the Claude in Chrome tools to list the open browser tabs. Reply with only CHROME_OK if that worked, or NOCHROME." < /dev/null 2>&1 | tail -1)
  [[ "$R3" == *CHROME_OK* ]] && ok "Claude điều khiển được Chrome" || bad "Claude chưa điều khiển được Chrome" "HƯỚNG DẪN Bước 3 (tiện ích Claude trong Chrome), rồi mở Chrome"
fi
if [ $FAIL = 0 ]; then
  print -P "\n%F{green}%BTẤT CẢ ĐỀU SẴN SÀNG.%b%f"
  read -q "?Thử làm 1 video mẫu (khoảng 2 phút, không tốn tín dụng)? [y/n] " && {
    print "\n(đang làm video mẫu...)"
    npx remotion render src/index.ts ReviewVideo out/sample-raw.mp4 --props=public/jobs/sample-justdun-z12/job.json --log=error \
      && python3 tools/master_review.py out/sample-raw.mp4 out/sample.mp4 --music public/jobs/sample-justdun-z12/music.mp3 \
      && tools/cleanup.sh >/dev/null && ok "Video mẫu: out/sample.mp4" && open out/sample.mp4; }
else
  print -P "\n%F{red}%BCòn việc cần làm ở các dòng đỏ phía trên.%b%f"
fi
read -k1 "?Bấm phím bất kỳ để đóng."
