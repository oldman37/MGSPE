# Test script for MGSPE API endpoints
Write-Host "`n=== Testing MGSPE API ===" -ForegroundColor Cyan

# Wait for server to be ready
Start-Sleep -Seconds 2

# Test 1: Health Check
Write-Host "`n1. Testing /health endpoint..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "   ✓ Health check passed" -ForegroundColor Green
    $health | ConvertTo-Json
} catch {
    Write-Host "   ✗ Health check failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 2: Root endpoint
Write-Host "`n2. Testing / (root) endpoint..." -ForegroundColor Yellow
try {
    $root = Invoke-RestMethod -Uri "http://localhost:8000/" -Method Get
    Write-Host "   ✓ Root endpoint passed" -ForegroundColor Green
    $root | ConvertTo-Json
} catch {
    Write-Host "   ✗ Root endpoint failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 3: API Docs
Write-Host "`n3. Testing /api/v1/docs endpoint..." -ForegroundColor Yellow
try {
    $docs = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/docs" -Method Get
    Write-Host "   ✓ API Docs accessible (Status: $($docs.StatusCode))" -ForegroundColor Green
} catch {
    Write-Host "   ✗ API Docs failed: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 4: Projection endpoint
Write-Host "`n4. Testing /api/v1/project endpoint..." -ForegroundColor Yellow
$testData = @{
    district_id = "test-district-001"
    current_revenue = 10000000
    current_expenses = 9500000
    population_growth_rate = 0.025
    inflation_rate = 0.03
    organic_revenue_growth = 0.02
    years_to_project = 10
    start_year = 2026
} | ConvertTo-Json

try {
    $projection = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/project" -Method Post -Body $testData -ContentType "application/json"
    Write-Host "   ✓ Projection endpoint passed" -ForegroundColor Green
    Write-Host "`n   Fiscal Cliff Year: $($projection.fiscal_cliff_year)" -ForegroundColor Cyan
    Write-Host "   Total Projections: $($projection.projections.Count) years`n" -ForegroundColor Cyan
} catch {
    Write-Host "   ✗ Projection endpoint failed: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n=== Test Complete ===" -ForegroundColor Cyan
