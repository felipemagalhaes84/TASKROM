@echo off
title TASKROM - To-Do List System

cd /d "%~dp0"

start "TASKROM Server" /min "%~dp0venv\Scripts\python.exe" -m streamlit run app.py --server.headless true --server.port 8501

timeout /t 5 /nobreak >nul

start "" chrome.exe "http://localhost:8501"

exit