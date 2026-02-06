# Quick script to check if MGSPE API server is running
Write-Host "Checking if MGSPE API server is running..." -ForegroundColor Cyan

try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/db/health" -Method GET -TimeoutSec 2
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Server is running on http://localhost:8000" -ForegroundColor Green
        Write-Host "API Docs: http://localhost:8000/api/v1/docs" -ForegroundColor Green
    }
} catch {
    Write-Host "❌ Server is NOT running" -ForegroundColor Red
    Write-Host "Start the server in a separate PowerShell window:" -ForegroundColor Yellow
    Write-Host "  cd C:\MGSPE" -ForegroundColor Yellow
    Write-Host "  .\start_server.ps1" -ForegroundColor Yellow
}
