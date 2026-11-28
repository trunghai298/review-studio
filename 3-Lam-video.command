#!/bin/zsh
# LÀM VIDEO: nhấp đúp, gõ số job trên bảng, Claude làm từ đầu đến cuối. Cứ để Chrome mở, đừng bấm vào Chrome khi Claude đang làm.
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
read "JOB?Số job trên bảng (ví dụ 12): "
JOB=$(print -r -- "$JOB" | tr -dc '0-9')
[ -z "$JOB" ] && { print "Chưa nhập số job."; read -k1; exit 1; }
print -P "%F{cyan}Claude bắt đầu làm job #$JOB. Bạn có thể xem trong cửa sổ này. Khi xong, bảng công việc sẽ ghi 'Ready for review'.%f"
MODEL=$(python3 -c "import json;print(json.load(open('config/board.json')).get('model','sonnet'))")
claude --chrome --model "$MODEL" "make job #$JOB"
