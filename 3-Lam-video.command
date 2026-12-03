#!/bin/zsh
# LÀM VIDEO: nhấp đúp, chọn 1 (Claude làm cả job) hoặc 2 (hoàn tất job Muse đã làm clip), gõ số job trên bảng. Cứ để Chrome mở, đừng bấm vào Chrome khi Claude đang làm.
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
print "  1 = Làm cả job (Claude làm từ đầu đến cuối)"
print "  2 = Hoàn tất job Muse đã làm clip (Status trên bảng = Clips ready)"
read "MODE?Chọn 1 hoặc 2 rồi Enter (Enter = 1): "
read "JOB?Số job trên bảng (ví dụ 12): "
JOB=$(print -r -- "$JOB" | tr -dc '0-9')
[ -z "$JOB" ] && { print "Chưa nhập số job."; read -k1; exit 1; }
MODEL=$(python3 -c "import json;print(json.load(open('config/board.json')).get('model','sonnet'))")
if [ "$MODE" = "2" ]; then
  print -P "%F{cyan}Claude lấy clip Muse đã tải lên Drive, kiểm tra lời, dựng video và tải lên Drive. Cứ để Chrome mở. Khi xong, bảng ghi 'Ready for review'.%f"
  claude --chrome --model "$MODEL" "finish job #$JOB"
else
  print -P "%F{cyan}Claude bắt đầu làm job #$JOB. Bạn có thể xem trong cửa sổ này. Khi xong, bảng công việc sẽ ghi 'Ready for review'.%f"
  claude --chrome --model "$MODEL" "make job #$JOB"
fi
