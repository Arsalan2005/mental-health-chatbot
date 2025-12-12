# Start Mental Health Chatbot Microservice

$env:PYTHONPATH = "C:\mental_health_chatbot"
Set-Location "C:\mental_health_chatbot"

Write-Host "Starting Mental Health Chatbot Microservice..." -ForegroundColor Green
Write-Host ""

& "C:\Users\arsal\anaconda3\envs\mental_health_env\python.exe" -m uvicorn api.main:app --reload --port 8000
