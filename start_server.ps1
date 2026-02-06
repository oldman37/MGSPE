# MGSPE Server Startup Script
Write-Host "Starting MGSPE API Server..." -ForegroundColor Cyan
Write-Host "Server will run on: http://localhost:8000" -ForegroundColor Green
Write-Host "API Docs: http://localhost:8000/api/v1/docs" -ForegroundColor Green
Write-Host "`nPress Ctrl+C to stop the server`n" -ForegroundColor Yellow

cd C:\MGSPE\backend
$env:PYTHONPATH="C:\MGSPE\backend"
& C:\MGSPE\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
