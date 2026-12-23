@echo off
setlocal
cd /d "%~dp0"
title Inpaint Lab
set "PYTHON=python"
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"
"%PYTHON%" -B web_demo.py --open
if errorlevel 1 (
  echo.
  echo Studio gagal dibuka. Periksa instalasi Python di README.md.
  pause
)
