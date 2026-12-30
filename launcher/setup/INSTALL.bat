@echo off
chcp 65001 >nul
title Macondo Launcher
if not exist "%~dp0setup\install.ps1" (
  echo.
  echo   请先把整个压缩包解压出来，再双击这个文件。
  echo   Please unpack the whole zip first, then double-click this file.
  echo.
  pause
  exit /b
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup\install.ps1" %*
echo.
pause
