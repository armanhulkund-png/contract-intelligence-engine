@echo off
title Contract Intelligence Engine Launcher

cd /d "%~dp0"

echo Starting Contract Intelligence Engine...

start "Contract Engine Backend" cmd /k "call venv\Scripts\activate.bat && python -m uvicorn app.main:app --reload"

timeout /t 3 /nobreak >nul

start "Contract Engine Frontend" cmd /k "call venv\Scripts\activate.bat && streamlit run frontend/app.py"

exit
