#!/bin/zsh
# XEM TIẾN ĐỘ: mở trang xem máy đang làm job nào, tới bước nào (cập nhật liên tục). Đóng cửa sổ này để tắt trang.
cd "${0:A:h}"
.venv/bin/python tools/progress_server.py
