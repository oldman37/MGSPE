# MGSPE Backend Setup Specification

**Document Created:** February 6, 2026  
**Project:** Municipal Growth & Sustainability Projection Engine (MGSPE)  
**Backend Location:** `C:\MGSPE\backend`  
**Technology Stack:** Python 3.11+, FastAPI, SQLAlchemy, Alembic, SQLite/PostgreSQL

---

## Table of Contents

1. [Current State Analysis](#current-state-analysis)
2. [Prerequisites](#prerequisites)
3. [Environment Setup](#environment-setup)
4. [Database Configuration](#database-configuration)
5. [Database Initialization](#database-initialization)
6. [Server Startup](#server-startup)
7. [Health Check Procedures](#health-check-procedures)
8. [Testing Setup](#testing-setup)
9. [Troubleshooting Guide](#troubleshooting-guide)
10. [Success Criteria Checklist](#success-criteria-checklist)
11. [Research References](#research-references)

---

## Current State Analysis

### What Exists

✅ **Backend Structure:**
- Complete FastAPI application in `app/` directory
- Main application file: `app/main.py`
- Configuration system: `app/config.py` with Pydantic Settings
- Database utilities: `app/database.py` with SQLAlchemy 2.0
- Models defined in `app/models/`
- Routers in `app/routers/` (projections, import_data, database)
- Services in `app/services/` (projection_engine)
- Repositories in `app/repositories/`

✅ **Dependencies:**
- `requirements.txt` with all necessary packages
- FastAPI 0.109.2
- SQLAlchemy 2.0.36
- Alembic 1.14.0
- Pydantic Settings 2.1.0
- Uvicorn with standard extras
- Testing libraries (pytest, httpx)

✅ **Database Migration System:**
- Alembic configuration: `alembic.ini`
- Environment script: `alembic/env.py`
- Two migration files:
  - `37122b7b44ad_initial_schema_with_districts_fiscal_.py` (initial schema)
  - `acd45c3f7c7b_add_state_column_to_districts.py` (adds state column)

✅ **Database File:**
- SQLite database exists: `mgspe.db` (plus WAL files)
- Test database: `test_mgspe.db`

✅ **Testing Infrastructure:**
- pytest configuration: `pytest.ini`
- Test fixtures: `tests/conftest.py`
- Multiple test files for API, repositories, projection engine

✅ **Data Seeding:**
- Seed script: `seed_data.py` with sample county data

✅ **Configuration Template:**
- `.env.example` file with all necessary environment variables

### What's Missing

❌ **No Virtual Environment:**
- No `venv/` directory exists in backend folder
- Python packages not isolated from system Python

❌ **No Active .env File:**
- `.env.example` exists but no actual `.env` file
- Application will use default values (INSECURE)

❌ **Unverified Migration Status:**
- Unknown if migrations have been applied to database
- May need to run `alembic upgrade head`

❌ **Server Not Running:**
- `alembic` command not recognized (not installed)
- No confirmed way to start development server

### Issues Identified

⚠️ **Security Concerns:**
- Default SECRET_KEY in config.py: `"INSECURE_DEFAULT_CHANGE_IN_PRODUCTION"`
- No actual .env file means security settings not configured

⚠️ **Version Compatibility:**
- Multiple Python versions available (3.13.2, 3.11.9)
- Requirements specify 3.11+ (both should work, but testing needed)

⚠️ **Database State:**
- Database file exists but migration status unknown
- May have schema drift or incomplete migrations

---

## Prerequisites

### System Requirements

**Operating System:**
- Windows 10/11 with PowerShell 5.1+

**Python Version:**
- Python 3.11 or higher (3.11.9 recommended based on current installation)
- Available in system PATH

**Required Tools:**
- PowerShell (included with Windows)
- Git (optional, for version control)
- Text editor (VS Code recommended)

### Verification Commands

Test Python installation:
```powershell
python --version
# Should output: Python 3.11.x or 3.13.x
```

Test pip availability:
```powershell
python -m pip --version
```

Check PowerShell execution policy:
```powershell
Get-ExecutionPolicy
# Should be: RemoteSigned or Unrestricted for current user
```

If restricted, enable script execution:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Environment Setup

### Step 1: Create Virtual Environment

Navigate to backend directory and create virtual environment:

```powershell
cd C:\MGSPE\backend
python -m venv venv
```

**What this does:**
- Creates `venv/` directory with isolated Python installation
- Includes `Scripts/` subdirectory with activation scripts
- Copies Python interpreter and pip into venv

**Expected output:**
```
C:\MGSPE\backend\venv\
├── Include/
├── Lib/
│   └── site-packages/
├── Scripts/
│   ├── Activate.ps1
│   ├── activate.bat
│   ├── deactivate.bat
│   ├── pip.exe
│   ├── pip3.exe
│   └── python.exe
└── pyvenv.cfg
```

### Step 2: Activate Virtual Environment

**For PowerShell (recommended):**
```powershell
.\venv\Scripts\Activate.ps1
```

**For CMD:**
```cmd
.\venv\Scripts\activate.bat
```

**Verification:**
After activation, your prompt should show `(venv)` prefix:
```powershell
(venv) PS C:\MGSPE\backend>
```

Verify Python is from venv:
```powershell
python -c "import sys; print(sys.executable)"
# Should output: C:\MGSPE\backend\venv\Scripts\python.exe
```

**Important Notes:**
- Virtual environment must be activated in EVERY new PowerShell session
- Add this to your workflow: `cd C:\MGSPE\backend; .\venv\Scripts\Activate.ps1`
- Virtual environment isolates dependencies from system Python

### Step 3: Upgrade pip

Ensure latest pip version (best practice):

```powershell
python -m pip install --upgrade pip
```

### Step 4: Install Dependencies

Install all packages from requirements.txt:

```powershell
pip install -r requirements.txt
```

**Expected packages installed:**
- fastapi==0.109.2
- uvicorn[standard]==0.27.1
- sqlalchemy==2.0.36
- alembic==1.14.0
- pydantic==2.6.1
- pydantic-settings==2.1.0
- pytest==8.0.0
- And ~20 more dependencies

**Verification:**
```powershell
pip list | Select-String "fastapi|uvicorn|alembic|sqlalchemy"
```

Expected output:
```
alembic                  1.14.0
fastapi                  0.109.2
SQLAlchemy               2.0.36
uvicorn                  0.27.1
```

**Troubleshooting installation:**
- If installation fails, ensure internet connection
- Check for firewall/proxy issues
- Try with `--no-cache-dir` flag if package cache corrupted
- For corporate networks, may need to specify proxy: `pip install -r requirements.txt --proxy=http://proxy:port`

---

## Database Configuration

### Step 1: Create .env File

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

### Step 2: Configure Environment Variables

Edit `.env` file with appropriate values:

```env
# MGSPE Environment Configuration

# Application Settings
APP_NAME="MGSPE API"
APP_VERSION="1.0.0"
DEBUG=True
ENVIRONMENT="development"

# API Configuration
API_V1_PREFIX="/api/v1"
ALLOWED_ORIGINS="http://localhost:3000,http://localhost:5173"

# Security - CRITICAL: CHANGE IN PRODUCTION
SECRET_KEY="your-super-secret-key-min-32-characters-long-change-this"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database Settings (Phase 2 - SQLite for development)
DATABASE_URL="sqlite:///./mgspe.db"
DB_ECHO=False
DB_POOL_SIZE=5
DB_MAX_OVERFLOW=10

# Logging
LOG_LEVEL="INFO"
```

**Configuration Notes:**

**SECRET_KEY:** 
- MUST be changed from default
- Minimum 32 characters
- Generate secure key with:
  ```powershell
  python -c "import secrets; print(secrets.token_urlsafe(32))"
  ```
- Example output: `"vK8x7n2M9p3L5q1R4s8T6u0W2y5Z3a7B4c9D1e6F8g2H"`

**DATABASE_URL Formats:**

*SQLite (Development):*
```env
# Relative path (creates in current directory)
DATABASE_URL="sqlite:///./mgspe.db"

# Absolute path
DATABASE_URL="sqlite:///C:/MGSPE/backend/mgspe.db"

# In-memory (for testing only)
DATABASE_URL="sqlite:///:memory:"
```

*PostgreSQL (Production):*
```env
DATABASE_URL="postgresql://username:password@localhost:5432/database_name"
# Or with psycopg2 explicitly:
DATABASE_URL="postgresql+psycopg2://username:password@localhost:5432/database_name"
```

**Special Character Escaping:**
If password contains special characters (`@`, `/`, `%`), URL-encode them:
```python
import urllib.parse
password = "p@ssw0rd!"
encoded = urllib.parse.quote_plus(password)
# Result: "p%40ssw0rd%21"
```

**CORS Origins:**
- `ALLOWED_ORIGINS`: Comma-separated list of frontend URLs
- Must match exactly (including port)
- For development: `http://localhost:5173` (Vite default)

**Logging Levels:**
- `DEBUG`: Shows SQL queries and detailed info
- `INFO`: Shows general application events (recommended for development)
- `WARNING`: Only warnings and errors
- `ERROR`: Only errors
- `CRITICAL`: Only critical errors

### Step 3: Verify Configuration Loading

Test configuration loading:

```powershell
python -c "from app.config import settings; print(f'DB: {settings.DATABASE_URL}'); print(f'Key: {settings.SECRET_KEY[:10]}...')"
```

Expected output:
```
DB: sqlite:///./mgspe.db
Key: vK8x7n2M9p...
```

**Troubleshooting:**
- If "ModuleNotFoundError: No module named 'app'": Ensure you're in `C:\MGSPE\backend` directory
- If still default SECRET_KEY: Check `.env` file exists and is in backend directory
- If config not loading: Check `.env` file encoding (should be UTF-8, no BOM)

---

## Database Initialization

### Step 1: Verify Alembic Installation

```powershell
alembic --version
```

Expected output:
```
alembic 1.14.0
```

### Step 2: Check Current Migration Status

```powershell
alembic current
```

**Possible outputs:**

*No migrations applied:*
```
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
```

*Migrations applied:*
```
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
acd45c3f7c7b (head)
```

### Step 3: View Migration History

```powershell
alembic history --verbose
```

Expected output:
```
Rev: acd45c3f7c7b (head)
Parent: 37122b7b44ad
Path: C:\MGSPE\backend\alembic\versions\acd45c3f7c7b_add_state_column_to_districts.py

    add state column to districts

    Revision ID: acd45c3f7c7b
    Revises: 37122b7b44ad
    Create Date: 2026-02-05 14:30:00.000000

Rev: 37122b7b44ad
Parent: <base>
Path: C:\MGSPE\backend\alembic\versions\37122b7b44ad_initial_schema_with_districts_fiscal_.py

    Initial schema with districts, fiscal_years, capital_triggers, scenarios, and audit_logs

    Revision ID: 37122b7b44ad
    Revises:
    Create Date: 2026-02-05 11:22:11.820234
```

### Step 4: Apply All Migrations

**If starting fresh or migrations not applied:**

```powershell
alembic upgrade head
```

Expected output:
```
INFO  [alembic.runtime.migration] Context impl SQLiteImpl.
INFO  [alembic.runtime.migration] Will assume non-transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 37122b7b44ad, Initial schema
INFO  [alembic.runtime.migration] Running upgrade 37122b7b44ad -> acd45c3f7c7b, add state column to districts
```

**Verify migration success:**
```powershell
alembic current
```

Should show:
```
acd45c3f7c7b (head)
```

### Step 5: Seed Sample Data (Optional)

Load sample data for development/testing:

```powershell
python seed_data.py
```

Expected output:
```
🌱 Seeding database with sample data...
✓ Created district: Sample County (ID: <uuid>)
✓ Created 6 historical fiscal years
✓ Created 5 capital triggers
✓ Created scenario: Conservative Growth
✓ Database seeded successfully!
```

**Re-running seed script:**
- Script checks for existing data
- If "Sample County" exists, will skip seeding
- To re-seed, delete database and re-run migrations

### Step 6: Verify Database Schema

Check tables were created:

```powershell
python -c "from app.database import engine; from sqlalchemy import inspect; print('\n'.join(inspect(engine).get_table_names()))"
```

Expected output:
```
alembic_version
audit_logs
capital_triggers
districts
fiscal_years
scenarios
```

**Database Schema Details:**

**districts:**
- `id` (String, PK): UUID primary key
- `name` (String): District name (unique)
- `state` (String): 2-letter state code  
- `total_assessed_property_value` (Numeric)
- `current_millage_rate` (Numeric)
- `bond_rating` (String, nullable)
- `created_at`, `updated_at` (DateTime)

**fiscal_years:**
- `id` (String, PK)
- `district_id` (String, FK → districts.id)
- `year` (Integer)
- `population_count` (Integer)
- `total_revenue`, `total_expenses` (Numeric)
- Revenue breakdown: `property_tax_revenue`, `sales_tax_revenue`, `other_revenue`
- Expense breakdown: `personnel_expenses`, `operational_expenses`, `capital_expenses`
- `is_actual` (Boolean): True for historical data, False for projections
- `created_at`, `updated_at` (DateTime)

**capital_triggers:**
- `id` (String, PK)
- `district_id` (String, FK → districts.id)
- `name`, `description` (String/Text)
- `trigger_population` (Integer): Population threshold
- `capital_cost`, `annual_operating_cost` (Numeric)
- `is_triggered` (Boolean)
- `triggered_year` (Integer, nullable)
- `priority` (Integer)
- `created_at`, `updated_at` (DateTime)

**scenarios:**
- `id` (String, PK)
- `district_id` (String, FK → districts.id)
- `name`, `description` (String/Text)
- `population_growth_rate` (Numeric)
- `revenue_growth_rate`, `expense_growth_rate` (Numeric)
- `is_default` (Boolean)
- `created_at`, `updated_at` (DateTime)

**audit_logs:**
- `id` (String, PK)
- `user_id`, `action`, `table_name` (String)
- `record_id` (String, nullable)
- `old_values`, `new_values` (Text, JSON)
- `ip_address`, `user_agent` (String)
- `timestamp` (DateTime, indexed)

### Migration Best Practices

**Creating new migrations:**
```powershell
# Auto-generate migration from model changes
alembic revision --autogenerate -m "description of changes"

# Manual migration
alembic revision -m "description of changes"
```

**Downgrading migrations:**
```powershell
# Downgrade one revision
alembic downgrade -1

# Downgrade to specific revision
alembic downgrade <revision_id>

# Downgrade all
alembic downgrade base
```

**Checking migration diffs:**
```powershell
alembic history
alembic current
alembic show <revision_id>
```

---

## Server Startup

### Development Server

**Method 1: Using FastAPI CLI (Recommended)**

```powershell
# Start development server with auto-reload
fastapi dev app/main.py
```

Expected output:
```
 FastAPI   Starting development server 🚀
           Searching for package file structure from directories
           with __init__.py files
           Importing from C:\MGSPE\backend

  module   🐍 app.main.py
  code     Importing the FastAPI app object from the module with
           the following code:

           from app.main import app

  app      Using import string: app.main:app

  server   Server started at http://127.0.0.1:8000
  server   Documentation at http://127.0.0.1:8000/docs

           Logs:

  INFO     Started server process [12345]
  INFO     Waiting for application startup.
  INFO     Application startup complete.
  INFO     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

**Method 2: Using Uvicorn Directly**

```powershell
# Start with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start with detailed logging
uvicorn app.main:app --reload --log-level debug

# Start on specific port
uvicorn app.main:app --reload --port 8080
```

**Method 3: Direct Python Execution (Not Recommended)**

```powershell
# This may work but lacks auto-reload
python -c "import uvicorn; uvicorn.run('app.main:app', host='0.0.0.0', port=8000)"
```

### Production Server

**For production deployment (NOT for development):**

```powershell
# Production mode - no reload, optimized
fastapi run app/main.py

# Or with Uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000

# With multiple workers (better performance)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Production Considerations:**
- Remove `--reload` flag (causes higher resource usage)
- Set `DEBUG=False` in `.env`
- Use proper SECRET_KEY
- Consider using reverse proxy (nginx, Apache)
- Enable HTTPS
- Set appropriate CORS origins (no wildcard '*')

### Server Configuration

**Common uvicorn flags:**
- `--reload`: Enable auto-reload on code changes (development only)
- `--host`: Bind socket to this host (0.0.0.0 for all interfaces)
- `--port`: Bind socket to this port (default: 8000)
- `--workers`: Number of worker processes (production)
- `--log-level`: Set log level (debug, info, warning, error, critical)
- `--access-log`: Enable access log
- `--proxy-headers`: Enable parsing X-Forwarded-* headers

**Accessing the application:**
- API Root: http://localhost:8000/
- API Documentation (Swagger UI): http://localhost:8000/api/v1/docs
- ReDoc Documentation: http://localhost:8000/api/v1/redoc
- OpenAPI JSON: http://localhost:8000/api/v1/openapi.json

---

## Health Check Procedures

### 1. Server Health Check

**Root endpoint:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/" -Method Get
```

Expected response:
```json
{
  "name": "MGSPE API",
  "version": "1.0.0",
  "environment": "development",
  "docs": "/api/v1/docs",
  "health": "/api/v1/projections/health"
}
```

### 2. Database Connection Verification

**Health endpoint:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/projections/health" -Method Get
```

Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2026-02-06T12:00:00.000000"
}
```

**Programmatic check:**
```powershell
python -c "from app.database import check_db_connection; print('Database:', 'OK' if check_db_connection() else 'FAILED')"
```

### 3. Migration Status Check

```powershell
alembic current --verbose
```

Should show current revision matches head:
```
Rev: acd45c3f7c7b (head)
```

### 4. Endpoint Availability Test

Test all major endpoints:

**List districts:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/database/districts" -Method Get
```

**Create test projection:**
```powershell
$body = @{
    district_id = "uuid-of-sample-county"
    scenario_id = "uuid-of-scenario"
    start_year = 2026
    end_year = 2035
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/projections/run" -Method Post -Body $body -ContentType "application/json"
```

### 5. API Documentation Verification

Open in browser:
```powershell
Start-Process "http://localhost:8000/api/v1/docs"
```

Verify:
- ✅ Swagger UI loads
- ✅ All endpoints listed
- ✅ Schemas documented
- ✅ "Try it out" functionality works

### 6. CORS Configuration Test

From frontend directory:
```powershell
# Start frontend server (assuming Vite)
cd C:\MGSPE\frontend
npm run dev

# Access frontend at http://localhost:5173
# Verify API calls work without CORS errors
```

### 7. Automated Health Check Script

Save as `health_check.ps1`:

```powershell
# MGSPE Backend Health Check Script

$baseUrl = "http://localhost:8000"
$passed = 0
$failed = 0

Write-Host "`n=== MGSPE Backend Health Check ===`n" -ForegroundColor Cyan

# Test 1: Root endpoint
Write-Host "1. Testing root endpoint..." -NoNewline
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/" -Method Get
    if ($response.name -eq "MGSPE API") {
        Write-Host " PASSED" -ForegroundColor Green
        $passed++
    } else {
        Write-Host " FAILED" -ForegroundColor Red
        $failed++
    }
} catch {
    Write-Host " FAILED (Error: $_)" -ForegroundColor Red
    $failed++
}

# Test 2: Health endpoint
Write-Host "2. Testing health endpoint..." -NoNewline
try {
    $response = Invoke-RestMethod -Uri "$baseUrl/api/v1/projections/health" -Method Get
    if ($response.status -eq "healthy") {
        Write-Host " PASSED" -ForegroundColor Green
        $passed++
    } else {
        Write-Host " FAILED" -ForegroundColor Red
        $failed++
    }
} catch {
    Write-Host " FAILED (Error: $_)" -ForegroundColor Red
    $failed++
}

# Test 3: Database connection
Write-Host "3. Testing database connection..." -NoNewline
try {
    $env:PYTHONPATH = "C:\MGSPE\backend"
    $result = python -c "from app.database import check_db_connection; print('OK' if check_db_connection() else 'FAILED')"
    if ($result -eq "OK") {
        Write-Host " PASSED" -ForegroundColor Green
        $passed++
    } else {
        Write-Host " FAILED" -ForegroundColor Red
        $failed++
    }
} catch {
    Write-Host " FAILED (Error: $_)" -ForegroundColor Red
    $failed++
}

# Test 4: API Documentation
Write-Host "4. Testing API documentation..." -NoNewline
try {
    $response = Invoke-WebRequest -Uri "$baseUrl/api/v1/docs" -Method Get
    if ($response.StatusCode -eq 200) {
        Write-Host " PASSED" -ForegroundColor Green
        $passed++
    } else {
        Write-Host " FAILED" -ForegroundColor Red
        $failed++
    }
} catch {
    Write-Host " FAILED (Error: $_)" -ForegroundColor Red
    $failed++
}

Write-Host "`n--- Results ---" -ForegroundColor Cyan
Write-Host "Passed: $passed" -ForegroundColor Green
Write-Host "Failed: $failed" -ForegroundColor Red

if ($failed -eq 0) {
    Write-Host "`n✅ All health checks passed!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "`n❌ Some health checks failed" -ForegroundColor Red
    exit 1
}
```

Run with:
```powershell
.\health_check.ps1
```

---

## Testing Setup

### Running Tests

**Run all tests:**
```powershell
pytest
```

**Run with verbose output:**
```powershell
pytest -v
```

**Run specific test file:**
```powershell
pytest tests/test_api_endpoints.py
```

**Run with coverage report:**
```powershell
pytest --cov=app --cov-report=html
```

**Run specific test markers:**
```powershell
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

### Test Configuration

**pytest.ini settings:**
```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --tb=short
    --strict-markers
markers =
    unit: Unit tests for individual components
    integration: Integration tests for API endpoints
    slow: Tests that take longer to run
```

### Test Database

Tests use separate SQLite database (`test_mgspe.db`):

```python
# In tests/conftest.py
TEST_DATABASE_URL = "sqlite:///./test_mgspe.db"
```

**Test isolation:**
- Each test function gets fresh database
- Tables created before test
- Tables dropped after test
- Ensures no test pollution

### Writing Tests

**Example test structure:**

```python
# tests/test_my_feature.py
import pytest
from fastapi.testclient import TestClient

def test_feature_endpoint(client):
    """Test feature endpoint returns expected data."""
    response = client.get("/api/v1/feature")
    assert response.status_code == 200
    assert "data" in response.json()

@pytest.mark.integration
def test_database_integration(test_db, sample_district):
    """Test database integration."""
    from app.repositories.district import DistrictRepository
    
    repo = DistrictRepository(test_db)
    district = repo.get_by_id(sample_district.id)
    assert district is not None
```

**Fixtures available (from conftest.py):**
- `test_db`: Fresh test database session
- `client`: TestClient for API testing
- `sample_district`: Pre-created district
- `sample_fiscal_year`: Pre-created fiscal year
- `sample_capital_trigger`: Pre-created trigger

### Test Coverage

**Generate coverage report:**
```powershell
pytest --cov=app --cov-report=html --cov-report=term
```

**View HTML report:**
```powershell
Start-Process htmlcov/index.html
```

**Coverage goals:**
- Overall: >80%
- Critical paths (repositories, services): >90%
- Routes/endpoints: >85%
- Models: >75%

---

## Troubleshooting Guide

### Issue: Virtual Environment Not Activating

**Symptoms:**
- `Activate.ps1` fails with execution policy error
- Script won't run

**Solutions:**

1. **Check execution policy:**
   ```powershell
   Get-ExecutionPolicy -List
   ```

2. **Set execution policy for current user:**
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

3. **Bypass for single session (not recommended):**
   ```powershell
   PowerShell -ExecutionPolicy Bypass -File .\venv\Scripts\Activate.ps1
   ```

4. **Use CMD instead of PowerShell:**
   ```cmd
   .\venv\Scripts\activate.bat
   ```

### Issue: "alembic: command not found"

**Symptoms:**
- Running `alembic` command fails
- Even after pip install

**Solutions:**

1. **Ensure virtual environment is activated:**
   ```powershell
   # Should see (venv) prefix
   python -c "import sys; print(sys.prefix)"
   # Should show venv path
   ```

2. **Reinstall alembic:**
   ```powershell
   pip uninstall alembic
   pip install alembic==1.14.0
   ```

3. **Use python -m instead:**
   ```powershell
   python -m alembic current
   python -m alembic upgrade head
   ```

4. **Check Scripts directory:**
   ```powershell
   Get-ChildItem .\venv\Scripts\alembic.exe
   ```

### Issue: Database Migration Fails

**Symptoms:**
- `alembic upgrade head` fails
- Database locked error
- Integrity constraint violations

**Solutions:**

1. **Check if database is in use:**
   ```powershell
   # Stop any running servers
   # Close any database browsers/tools
   ```

2. **Check migration file for errors:**
   ```powershell
   # View migration content
   Get-Content .\alembic\versions\<revision>.py
   ```

3. **Force reset (CAUTION: loses data):**
   ```powershell
   # Backup first
   Copy-Item mgspe.db mgspe.db.backup

   # Delete database
   Remove-Item mgspe.db, mgspe.db-shm, mgspe.db-wal -ErrorAction SilentlyContinue

   # Re-run migrations
   alembic upgrade head
   ```

4. **Check alembic_version table:**
   ```powershell
   python -c "from sqlalchemy import create_engine, text; e = create_engine('sqlite:///./mgspe.db'); print(e.connect().execute(text('SELECT version_num FROM alembic_version')).fetchone())"
   ```

### Issue: ModuleNotFoundError

**Symptoms:**
- `ModuleNotFoundError: No module named 'app'`
- Import errors when running Python

**Solutions:**

1. **Verify current directory:**
   ```powershell
   Get-Location
   # Should be: C:\MGSPE\backend
   ```

2. **Check Python path:**
   ```powershell
   python -c "import sys; print('\n'.join(sys.path))"
   ```

3. **Explicitly set PYTHONPATH:**
   ```powershell
   $env:PYTHONPATH = "C:\MGSPE\backend"
   python -c "from app.config import settings; print(settings.APP_NAME)"
   ```

4. **Run from correct location:**
   ```powershell
   cd C:\MGSPE\backend
   python -c "from app.config import settings; print(settings.APP_NAME)"
   ```

### Issue: Server Won't Start / Port Conflict

**Symptoms:**
- "Address already in use" error
- Port 8000 already bound

**Solutions:**

1. **Find process using port:**
   ```powershell
   Get-NetTCPConnection -LocalPort 8000 | Select-Object -Property OwningProcess | Get-Unique
   ```

2. **Kill process:**
   ```powershell
   $pid = (Get-NetTCPConnection -LocalPort 8000).OwningProcess
   Stop-Process -Id $pid -Force
   ```

3. **Use different port:**
   ```powershell
   uvicorn app.main:app --reload --port 8080
   ```

4. **Check all running Python processes:**
   ```powershell
   Get-Process python
   # Kill specific process if needed
   Stop-Process -Name python -Force
   ```

### Issue: CORS Errors from Frontend

**Symptoms:**
- Frontend can't connect to API
- "CORS policy" errors in browser console
- "Access-Control-Allow-Origin" errors

**Solutions:**

1. **Check ALLOWED_ORIGINS in .env:**
   ```env
   ALLOWED_ORIGINS="http://localhost:5173,http://localhost:3000"
   ```

2. **Verify frontend URL matches exactly:**
   - Including protocol (http vs https)
   - Including port
   - No trailing slash

3. **Check CORS middleware in main.py:**
   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=settings.allowed_origins_list,
       allow_credentials=True,
       allow_methods=["GET", "POST", "PUT", "DELETE"],
       allow_headers=["*"],
   )
   ```

4. **Restart backend server after .env changes**

### Issue: SQLite Database Locked

**Symptoms:**
- "database is locked" error
- Operations timeout

**Solutions:**

1. **Close all connections:**
   ```powershell
   # Stop server
   # Close any SQLite browser tools
   ```

2. **Check for WAL files:**
   ```powershell
   Get-ChildItem *.db*
   # Remove WAL files if safe
   Remove-Item mgspe.db-wal, mgspe.db-shm
   ```

3. **Enable WAL mode properly:**
   ```python
   # Already configured in app/database.py
   # SQLite pragma settings applied on connect
   ```

4. **Use connection pool properly:**
   - Don't hold connections open
   - Use context managers
   - Let FastAPI dependency injection handle lifecycle

### Issue: Tests Fail

**Symptoms:**
- Pytest failures
- Import errors in tests
- Database errors in tests

**Solutions:**

1. **Ensure test database is clean:**
   ```powershell
   Remove-Item test_mgspe.db -ErrorAction SilentlyContinue
   pytest
   ```

2. **Run single test for debugging:**
   ```powershell
   pytest tests/test_api_endpoints.py::test_specific_function -v -s
   ```

3. **Check fixtures:**
   ```powershell
   pytest --fixtures
   ```

4. **Update test dependencies:**
   ```powershell
   pip install --upgrade pytest pytest-asyncio httpx
   ```

### Issue: Environment Variables Not Loading

**Symptoms:**
- Still using default SECRET_KEY
- Settings not reflecting .env file

**Solutions:**

1. **Verify .env file exists:**
   ```powershell
   Test-Path .env
   ```

2. **Check file encoding:**
   ```powershell
   # Open in notepad, save as UTF-8 without BOM
   notepad .env
   ```

3. **Verify .env location:**
   ```powershell
   Get-Location
   # Must be in C:\MGSPE\backend
   ```

4. **Test manual load:**
   ```powershell
   python -c "from dotenv import load_dotenv; load_dotenv(); import os; print(os.getenv('SECRET_KEY'))"
   ```

5. **Restart Python process:**
   - Settings loaded once at import
   - Changes require restart

### Common Error Messages

**"No module named 'pydantic_settings'"**
```powershell
pip install pydantic-settings==2.1.0
```

**"ImportError: attempted relative import with no known parent package"**
```powershell
# Don't run files directly, use uvicorn
uvicorn app.main:app --reload
```

**"Failed to establish a new connection: [Errno 10061]"**
- Server not running
- Wrong port
- Firewall blocking

**"RuntimeError: Event loop is closed"**
- AsyncIO issue
- Usually in tests
- Check pytest-asyncio configuration

---

## Success Criteria Checklist

### ✅ Environment Setup Complete

- [ ] Virtual environment created at `C:\MGSPE\backend\venv`
- [ ] Virtual environment can be activated successfully
- [ ] `(venv)` prefix shows in terminal
- [ ] Python from venv: `python -c "import sys; print(sys.executable)"`
- [ ] All packages from requirements.txt installed
- [ ] Can import FastAPI: `python -c "import fastapi; print(fastapi.__version__)"`
- [ ] Can import SQLAlchemy: `python -c "import sqlalchemy; print(sqlalchemy.__version__)"`
- [ ] Can import Alembic: `python -c "import alembic; print(alembic.__version__)"`

### ✅ Configuration Complete

- [ ] `.env` file exists in backend directory
- [ ] SECRET_KEY changed from default
- [ ] DATABASE_URL configured correctly
- [ ] ALLOWED_ORIGINS includes frontend URL
- [ ] Configuration loads: `python -c "from app.config import settings; print(settings.APP_NAME)"`
- [ ] Settings reflect .env values (not defaults)

### ✅ Database Setup Complete

- [ ] `alembic --version` command works
- [ ] Migration history visible: `alembic history`
- [ ] Migrations applied: `alembic current` shows head revision
- [ ] Database file exists: `mgspe.db`
- [ ] All tables created (6 tables)
- [ ] Can query database: `python -c "from app.database import check_db_connection; print(check_db_connection())"`
- [ ] Sample data loaded (optional): `python seed_data.py`

### ✅ Server Running

- [ ] Server starts without errors
- [ ] Can access root: http://localhost:8000/
- [ ] Can access docs: http://localhost:8000/api/v1/docs
- [ ] Health check passes: http://localhost:8000/api/v1/projections/health
- [ ] No CORS errors when accessing from frontend
- [ ] Auto-reload works (edit file, see reload message)

### ✅ Testing Works

- [ ] `pytest` command runs successfully
- [ ] All tests pass (or known failures documented)
- [ ] Test database created automatically
- [ ] Coverage report generates: `pytest --cov=app`
- [ ] Can run individual test files

### ✅ API Functionality

- [ ] Can list districts: GET `/api/v1/database/districts`
- [ ] Can create projection: POST `/api/v1/projections/run`
- [ ] Can import data: POST `/api/v1/import/csv`
- [ ] Error responses formatted correctly
- [ ] API documentation complete and accurate

### ✅ Development Workflow

- [ ] Can activate venv, start server with single command
- [ ] Code changes trigger auto-reload
- [ ] Logging shows SQL queries when DEBUG=True
- [ ] Can view logs in terminal
- [ ] Can debug with breakpoints
- [ ] Frontend can communicate with backend

### ✅ Documentation

- [ ] README.md has setup instructions
- [ ] API docs accessible via Swagger UI
- [ ] Environment variables documented
- [ ] Migration history clear
- [ ] Troubleshooting steps available

---

## Research References

### 1. Official Python venv Documentation
**Source:** https://docs.python.org/3/library/venv.html  
**Key Topics:**
- Creating virtual environments on Windows
- Activation scripts for PowerShell vs CMD
- Best practices for virtual environment management
- Understanding venv directory structure
- Virtual environment isolation principles

### 2. FastAPI Deployment Guide
**Source:** https://fastapi.tiangolo.com/deployment/manually/  
**Key Topics:**
- ASGI server concepts
- Using Uvicorn for development and production
- `fastapi run` vs `uvicorn` commands
- Server configuration options
- Production deployment considerations

### 3. Alembic Tutorial & Documentation
**Source:** https://alembic.sqlalchemy.org/en/latest/tutorial.html  
**Key Topics:**
- Migration environment setup
- Creating and managing migrations
- Upgrade, downgrade, and current commands
- Migration history and revision identifiers
- Auto-generation with --autogenerate
- Database URL configuration in alembic.ini

### 4. SQLAlchemy 2.0 Engine Configuration
**Source:** https://docs.sqlalchemy.org/en/20/core/engines.html  
**Key Topics:**
- Database URL formats and construction
- URL.create() for programmatic URL building
- Special character escaping in passwords
- Connection pooling configuration
- SQLite vs PostgreSQL connection strings
- Engine creation best practices
- Connection pool management

### 5. Pydantic Settings Management
**Source:** https://docs.pydantic.dev/usage/settings/  
**Key Topics:**
- Environment variable loading with Pydantic
- .env file configuration
- SettingsConfigDict options
- Type validation for settings
- Nested settings models
- Dynamic settings updates

### 6. pytest Testing Framework
**Source:** https://docs.pytest.org/  
**Key Topics:**
- pytest configuration with pytest.ini
- Fixture design and usage
- Test markers and parameterization
- Coverage reporting with pytest-cov
- Test database isolation patterns
- Async test support with pytest-asyncio

### 7. FastAPI Testing Documentation
**Source:** https://fastapi.tiangolo.com/tutorial/testing/  
**Key Topics:**
- TestClient for API testing
- Dependency override patterns
- Database fixture setup for tests
- Mocking external services
- Testing CORS and middleware

### 8. SQLite on Windows Best Practices
**Source:** https://www.sqlite.org/wal.html  
**Key Topics:**
- Write-Ahead Logging (WAL) mode
- Database locking behavior
- Windows-specific considerations
- PRAGMA settings for SQLite
- Connection pooling with SQLite

### 9. Windows PowerShell Execution Policies
**Source:** https://docs.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies  
**Key Topics:**
- Execution policy scopes
- RemoteSigned vs Unrestricted
- Set-ExecutionPolicy cmdlet
- Security implications
- Bypass options for scripts

### 10. Python Package Management with pip
**Source:** https://pip.pypa.io/en/stable/  
**Key Topics:**
- requirements.txt format
- Installing from requirements file
- Upgrading packages
- Virtual environment pip isolation
- Proxy and corporate network configuration

---

## Appendix A: Quick Reference Commands

### Daily Development Workflow

```powershell
# 1. Navigate to backend
cd C:\MGSPE\backend

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Start development server
fastapi dev app/main.py

# Alternative: Use Uvicorn
uvicorn app.main:app --reload

# 4. In another terminal, run tests
pytest

# 5. Check API health
Invoke-RestMethod http://localhost:8000/api/v1/projections/health
```

### One-Line Server Start

```powershell
cd C:\MGSPE\backend; .\venv\Scripts\Activate.ps1; fastapi dev app/main.py
```

### Database Management

```powershell
# Check migration status
alembic current

# Apply all pending migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history --verbose

# Seed sample data
python seed_data.py
```

### Testing Commands

```powershell
# Run all tests
pytest

# Run with output
pytest -v

# Run specific file
pytest tests/test_api_endpoints.py

# Run with coverage
pytest --cov=app --cov-report=html

# Run marked tests
pytest -m unit
```

### Health Checks

```powershell
# Quick health check
Invoke-RestMethod http://localhost:8000/api/v1/projections/health

# Full API info
Invoke-RestMethod http://localhost:8000/

# Test database connection
python -c "from app.database import check_db_connection; print('OK' if check_db_connection() else 'FAILED')"

# Check configuration
python -c "from app.config import settings; print(f'Environment: {settings.ENVIRONMENT}, Debug: {settings.DEBUG}')"
```

### Troubleshooting Commands

```powershell
# Find process on port 8000
Get-NetTCPConnection -LocalPort 8000 | Select-Object OwningProcess

# Kill process using port
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess -Force

# Check Python version
python --version

# Verify virtual environment
python -c "import sys; print(sys.prefix)"

# List installed packages
pip list

# Check specific package
pip show fastapi
```

---

## Appendix B: Environment Variable Reference

### Complete .env Template

```env
# ========================================
# MGSPE Backend Configuration
# ========================================

# Application Metadata
APP_NAME="MGSPE API"
APP_VERSION="1.0.0"

# Environment Configuration
DEBUG=True                          # Set to False in production
ENVIRONMENT="development"           # development | staging | production

# API Configuration
API_V1_PREFIX="/api/v1"
ALLOWED_ORIGINS="http://localhost:3000,http://localhost:5173,http://localhost:8080"

# Security Configuration
# CRITICAL: Generate new key for production
# Generate with: python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY="your-super-secret-key-min-32-characters-long"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database Configuration
# SQLite (Development):
DATABASE_URL="sqlite:///./mgspe.db"
# PostgreSQL (Production):
# DATABASE_URL="postgresql+psycopg2://username:password@localhost:5432/mgspe"

# Database Options
DB_ECHO=False                       # Set to True to see SQL queries
DB_POOL_SIZE=5                      # Connection pool size (PostgreSQL only)
DB_MAX_OVERFLOW=10                  # Max overflow connections (PostgreSQL only)

# Logging Configuration
LOG_LEVEL="INFO"                    # DEBUG | INFO | WARNING | ERROR | CRITICAL

# Azure AD Authentication (Phase 3 - Future)
# AZURE_AD_TENANT_ID=""
# AZURE_AD_CLIENT_ID=""
# AZURE_AD_CLIENT_SECRET=""

# Email Configuration (Future)
# SMTP_HOST=""
# SMTP_PORT=587
# SMTP_USER=""
# SMTP_PASSWORD=""
# SMTP_TLS=True

# Background Tasks (Future)
# CELERY_BROKER_URL="redis://localhost:6379/0"
# CELERY_RESULT_BACKEND="redis://localhost:6379/0"
```

### Variable Descriptions

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `APP_NAME` | string | "MGSPE API" | Application name displayed in API |
| `APP_VERSION` | string | "1.0.0" | Semantic version number |
| `DEBUG` | boolean | False | Enable debug mode (verbose logging) |
| `ENVIRONMENT` | string | "development" | Runtime environment identifier |
| `API_V1_PREFIX` | string | "/api/v1" | API route prefix |
| `ALLOWED_ORIGINS` | string | localhost URLs | Comma-separated CORS origins |
| `SECRET_KEY` | string | INSECURE | JWT signing key (min 32 chars) |
| `ALGORITHM` | string | "HS256" | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | integer | 30 | JWT token lifetime |
| `DATABASE_URL` | string | sqlite:/// | SQLAlchemy database URL |
| `DB_ECHO` | boolean | False | Log SQL queries |
| `DB_POOL_SIZE` | integer | 5 | Connection pool size |
| `DB_MAX_OVERFLOW` | integer | 10 | Max overflow connections |
| `LOG_LEVEL` | string | "INFO" | Python logging level |

---

## Appendix C: Common API Endpoints

### Base URLs

- **Root:** http://localhost:8000/
- **API Prefix:** http://localhost:8000/api/v1
- **Docs:** http://localhost:8000/api/v1/docs
- **ReDoc:** http://localhost:8000/api/v1/redoc

### Health & Status

**GET /api/v1/projections/health**
- Response: `{"status": "healthy", "database": "connected", "timestamp": "..."}`

**GET /**
- Response: API metadata and documentation links

### Districts

**GET /api/v1/database/districts**
- List all districts

**GET /api/v1/database/districts/{id}**
- Get specific district by ID

**POST /api/v1/database/districts**
- Create new district

**PUT /api/v1/database/districts/{id}**
- Update district

**DELETE /api/v1/database/districts/{id}**
- Delete district

### Projections

**POST /api/v1/projections/run**
- Run fiscal projection
- Body: `{"district_id": "uuid", "scenario_id": "uuid", "start_year": 2026, "end_year": 2035}`

**GET /api/v1/projections/{id}**
- Get projection results

### Data Import

**POST /api/v1/import/csv**
- Import CSV data
- Multipart form with file upload

### Scenarios

**GET /api/v1/database/scenarios**
- List all scenarios

**POST /api/v1/database/scenarios**
- Create new scenario

---

**End of Document**

This specification provides complete, step-by-step instructions for setting up the MGSPE backend on Windows. Follow each section in order for successful configuration.

**Next Steps:**
1. Complete environment setup
2. Verify all health checks pass
3. Run test suite
4. Access API documentation
5. Begin development or deployment
