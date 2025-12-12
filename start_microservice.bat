@echo off
REM Start Mental Health Chatbot Microservice

cd /d "%~dp0"

echo Starting Mental Health Chatbot Microservice...
echo.

C:\Users\arsal\anaconda3\envs\mental_health_env\python.exe -m uvicorn api.main:app --reload --port 8000

pause
