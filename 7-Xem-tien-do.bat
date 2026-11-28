@echo off
rem XEM TIEN DO: mo trang tien do (cap nhat lien tuc). Dong cua so nay de tat trang.
cd /d "%~dp0"
".venv\Scripts\python.exe" tools\progress_server.py
