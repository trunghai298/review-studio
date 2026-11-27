#!/bin/zsh
# BẬT CHẠY TỰ ĐỘNG: cứ 10 phút máy tự xem bảng; job nào có Status = Queued thì tự làm, không cần ai ngồi. Nhấp đúp 1 lần là bật.
cd "${0:A:h}"
P="$HOME/Library/LaunchAgents/com.reviewstudio.runner.plist"
mkdir -p "$HOME/Library/LaunchAgents" logs
cat > "$P" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.reviewstudio.runner</string>
  <key>ProgramArguments</key><array><string>$PWD/.venv/bin/python</string><string>$PWD/tools/run_queue.py</string></array>
  <key>WorkingDirectory</key><string>$PWD</string>
  <key>StartInterval</key><integer>600</integer>
  <key>StandardOutPath</key><string>$PWD/logs/launchd.log</string>
  <key>StandardErrorPath</key><string>$PWD/logs/launchd.log</string>
</dict></plist>
PL
launchctl bootout gui/$(id -u) "$P" 2>/dev/null
launchctl bootstrap gui/$(id -u) "$P" && print -P "%F{green}✓ Đã bật. Máy sẽ tự làm các job 'Queued' mỗi 10 phút.%f"
print "Lưu ý: để máy luôn bật (không ngủ), Chrome luôn mở; dùng một hồ sơ Chrome khác cho việc riêng. Tắt: nhấp đúp 5-Tat-chay-tu-dong.command"
read -k1 "?Bấm phím bất kỳ để đóng."
