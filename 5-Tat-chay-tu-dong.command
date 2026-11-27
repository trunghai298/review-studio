#!/bin/zsh
# TẮT CHẠY TỰ ĐỘNG.
P="$HOME/Library/LaunchAgents/com.reviewstudio.runner.plist"
launchctl bootout gui/$(id -u) "$P" 2>/dev/null; rm -f "$P"
print -P "%F{green}✓ Đã tắt chạy tự động.%f"
read -k1 "?Bấm phím bất kỳ để đóng."
