# Test Frontend-Backend Integration
# Verifies that the frontend can successfully communicate with the backend API

Write-Host "`n=== MGSPE Frontend-Backend Integration Test ===" -ForegroundColor Cyan
Write-Host "Testing connectivity and data flow between React frontend and FastAPI backend`n" -ForegroundColor Gray

# Test 1: Backend Health Check
Write-Host "[1/5] Testing Backend Health..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/db/health" -Method Get
    Write-Host "  [OK] Backend is healthy" -ForegroundColor Green
    Write-Host "    Database: $($health.database_url)" -ForegroundColor Gray
    Write-Host "    Tables: Districts=$($health.tables.districts), FiscalYears=$($health.tables.fiscal_years), Triggers=$($health.tables.capital_triggers)" -ForegroundColor Gray
} catch {
    Write-Host "  [FAIL] Backend health check failed: $_" -ForegroundColor Red
    Write-Host "`nMake sure the backend server is running: python backend/main.py" -ForegroundColor Yellow
    exit 1
}

# Test 2: Frontend Server Check
Write-Host "`n[2/5] Testing Frontend Server..." -ForegroundColor Yellow
try {
    $frontend = Invoke-WebRequest -Uri "http://localhost:5173" -UseBasicParsing -TimeoutSec 5
    if ($frontend.StatusCode -eq 200) {
        Write-Host "  [OK] Frontend server is running" -ForegroundColor Green
        Write-Host "    URL: http://localhost:5173/" -ForegroundColor Gray
    }
} catch {
    Write-Host "  [FAIL] Frontend server check failed: $_" -ForegroundColor Red
    Write-Host "`nMake sure the frontend dev server is running: cd frontend && npm run dev" -ForegroundColor Yellow
    exit 1
}

# Test 3: Get Districts
Write-Host "`n[3/5] Testing Get Districts Endpoint..." -ForegroundColor Yellow
try {
    $districts = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/db/districts" -Method Get
    Write-Host "  [OK] Retrieved $($districts.Count) district(s)" -ForegroundColor Green
    if ($districts.Count -gt 0) {
        $district = $districts[0]
        Write-Host "    Sample District:" -ForegroundColor Gray
        Write-Host "      Name: $($district.name)" -ForegroundColor Gray
        Write-Host "      ID: $($district.id)" -ForegroundColor Gray
        Write-Host "      Population: $($district.population)" -ForegroundColor Gray
    }
} catch {
    Write-Host "  [FAIL] Get districts failed: $_" -ForegroundColor Red
    exit 1
}

# Test 4: Run Projection from Database
Write-Host "`n[4/5] Testing Database Projection..." -ForegroundColor Yellow
try {
    $districtId = $districts[0].id
    $body = @{
        district_id = $districtId
        years_to_project = 20
        population_growth_rate = 0.025
        revenue_growth_rate = 0.02
        expense_inflation_rate = 0.03
    } | ConvertTo-Json

    $projection = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/project/from-database" `
        -Method Post `
        -Body $body `
        -ContentType "application/json"

    Write-Host "  [OK] Projection completed successfully" -ForegroundColor Green
    Write-Host "    District: $($projection.district_name)" -ForegroundColor Gray
    Write-Host "    Years Projected: $($projection.yearly_projections.Count)" -ForegroundColor Gray
    
    $firstYear = $projection.yearly_projections[0]
    $lastYear = $projection.yearly_projections[-1]
    
    Write-Host "    Starting Year ($($firstYear.year)):" -ForegroundColor Gray
    Write-Host "      Revenue: $([math]::Round($firstYear.total_revenue / 1000000, 2))M" -ForegroundColor Gray
    Write-Host "      Expenses: $([math]::Round($firstYear.total_expenses / 1000000, 2))M" -ForegroundColor Gray
    Write-Host "      Fund Balance: $([math]::Round($firstYear.fund_balance / 1000000, 2))M" -ForegroundColor Gray
    
    Write-Host "    Final Year ($($lastYear.year)):" -ForegroundColor Gray
    Write-Host "      Revenue: $([math]::Round($lastYear.total_revenue / 1000000, 2))M" -ForegroundColor Gray
    Write-Host "      Expenses: $([math]::Round($lastYear.total_expenses / 1000000, 2))M" -ForegroundColor Gray
    Write-Host "      Fund Balance: $([math]::Round($lastYear.fund_balance / 1000000, 2))M" -ForegroundColor Gray

    if ($projection.fired_triggers -and $projection.fired_triggers.Count -gt 0) {
        Write-Host "    Capital Triggers Fired: $($projection.fired_triggers.Count)" -ForegroundColor Yellow
        foreach ($trigger in $projection.fired_triggers) {
            Write-Host "      - $($trigger.trigger_name) (Year $($trigger.year_fired), Cost: $([math]::Round($trigger.cost / 1000000, 2))M)" -ForegroundColor Yellow
        }
    }

    if ($projection.solvency_alerts -and $projection.solvency_alerts.Count -gt 0) {
        Write-Host "    Solvency Alerts: $($projection.solvency_alerts.Count)" -ForegroundColor Red
        foreach ($alert in $projection.solvency_alerts) {
            Write-Host "      - Year $($alert.year): $($alert.message)" -ForegroundColor Red
            if ($alert.tax_hike_percentage) {
                Write-Host "        Tax Hike Required: $([math]::Round($alert.tax_hike_percentage, 2))%" -ForegroundColor Red
            }
        }
    } else {
        Write-Host "    No Solvency Alerts - District remains fiscally sound" -ForegroundColor Green
    }

} catch {
    Write-Host "  [FAIL] Projection failed: $_" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = [System.IO.StreamReader]::new($_.Exception.Response.GetResponseStream())
        $errorBody = $reader.ReadToEnd()
        Write-Host "    Error details: $errorBody" -ForegroundColor Red
    }
    exit 1
}

# Test 5: API Types Match Frontend
Write-Host "`n[5/5] Verifying API Response Structure..." -ForegroundColor Yellow
$requiredFields = @("district_name", "yearly_projections", "fired_triggers", "solvency_alerts")
$allPresent = $true

foreach ($field in $requiredFields) {
    if ($projection.PSObject.Properties.Name -contains $field) {
        Write-Host "  [OK] Field '$field' present" -ForegroundColor Green
    } else {
        Write-Host "  [FAIL] Field '$field' missing" -ForegroundColor Red
        $allPresent = $false
    }
}

if ($projection.yearly_projections.Count -gt 0) {
    $yearlyFields = @("year", "population", "total_revenue", "total_expenses", "fund_balance")
    $firstProjection = $projection.yearly_projections[0]
    
    foreach ($field in $yearlyFields) {
        if ($firstProjection.PSObject.Properties.Name -contains $field) {
            Write-Host "  [OK] YearlyProjection field '$field' present" -ForegroundColor Green
        } else {
            Write-Host "  [FAIL] YearlyProjection field '$field' missing" -ForegroundColor Red
            $allPresent = $false
        }
    }
}

# Summary
Write-Host "`n=== Test Summary ===" -ForegroundColor Cyan
if ($allPresent) {
    Write-Host "[SUCCESS] All integration tests passed!" -ForegroundColor Green
    Write-Host "`nFrontend is ready to use at: http://localhost:5173/" -ForegroundColor Cyan
    Write-Host "Backend API is running at: http://localhost:8000/" -ForegroundColor Cyan
    Write-Host "`nNext steps:" -ForegroundColor Yellow
    Write-Host "  1. Open http://localhost:5173/ in your browser" -ForegroundColor Gray
    Write-Host "  2. Adjust growth assumptions using the sliders" -ForegroundColor Gray
    Write-Host "  3. Click 'Run Projection' to see results" -ForegroundColor Gray
    Write-Host "  4. View KPIs, charts, and solvency alerts" -ForegroundColor Gray
} else {
    Write-Host "[FAIL] Some tests failed - check the output above" -ForegroundColor Red
    exit 1
}
