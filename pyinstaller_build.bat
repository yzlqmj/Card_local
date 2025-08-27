@echo off
echo 正在使用PyInstaller打包...
uv run pyinstaller --noconfirm --onedir --windowed --icon=ico.ico main.py
echo 打包完成。
pause