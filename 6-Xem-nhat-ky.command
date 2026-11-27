#!/bin/zsh
# XEM NHẬT KÝ: máy đã tự làm gì hôm nay.
cd "${0:A:h}"; L="logs/runner-$(date +%F).log"
[ -f "$L" ] && open -a TextEdit "$L" || { print "Hôm nay chưa có job nào chạy tự động."; read -k1; }
