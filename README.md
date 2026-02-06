# MGSPE Phase 1 - README

## Getting Started

### Backend Setup

1. **Create virtual environment:**
   ```powershell
   cd backend
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Create environment file:**
   ```powershell
   cp .env.example .env
   ```

4. **Run the backend:**
   ```powershell
   cd app
   python main.py
   ```
   
   Or with uvicorn directly:
   ```powershell
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Access the API:**
   - API Docs: http://localhost:8000/api/v1/docs
   - Health Check: http://localhost:8000/health

### Run Tests

```powershell
cd backend
pytest -v
```

### Frontend Setup

1. **Open the frontend:**
   Simply open `frontend/index.html` in your browser, or use a local server:
   
   ```powershell
   cd frontend
   python -m http.server 3000
   ```
   
   Then navigate to: http://localhost:3000

2. **Make sure the backend is running** at http://localhost:8000

### Usage

1. Adjust the projection parameters in the left panel
2. Click "Run Projection"
3. View the results:
   - KPI cards show fiscal cliff year and net position
   - Chart displays revenue vs. expenses over time

## Phase 1 Complete! ✅

You've implemented:
- ✅ FastAPI backend with mathematical projection engine
- ✅ Layer A: Linear compound growth calculations
- ✅ Input validation with Pydantic
- ✅ CORS security configuration
- ✅ Comprehensive unit and integration tests
- ✅ Interactive frontend with Chart.js visualization
- ✅ API documentation (Swagger/OpenAPI)

## Next Steps: Phase 2

Phase 2 will add:
- PostgreSQL database
- Data persistence
- Capital trigger logic (Layer B)
- CSV import functionality
