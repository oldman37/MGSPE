# MGSPE Test Suite

Comprehensive test suite for Phase 2 database integration.

## Test Structure

```
tests/
├── conftest.py              # Pytest fixtures and configuration
├── test_repositories.py     # Unit tests for repository layer
├── test_projection_engine.py # Unit tests for projection engine
└── test_api_endpoints.py    # Integration tests for API endpoints
```

## Running Tests

### Run all tests
```bash
pytest
```

### Run specific test file
```bash
pytest tests/test_repositories.py
pytest tests/test_projection_engine.py
pytest tests/test_api_endpoints.py
```

### Run specific test class
```bash
pytest tests/test_repositories.py::TestDistrictRepository
pytest tests/test_api_endpoints.py::TestProjectionEndpoints
```

### Run specific test
```bash
pytest tests/test_repositories.py::TestDistrictRepository::test_create_district
```

### Run with coverage
```bash
pytest --cov=app --cov-report=html
```

### Run with verbose output
```bash
pytest -v
```

### Run only unit tests
```bash
pytest -m unit
```

### Run only integration tests
```bash
pytest -m integration
```

## Test Coverage

### Repository Tests (`test_repositories.py`)
- **DistrictRepository**: CRUD operations, name lookup, UUID/string compatibility
- **FiscalYearRepository**: Create, upsert, district filtering, latest year retrieval
- **CapitalTriggerRepository**: Pending triggers, district filtering, mark as fired
- **ScenarioRepository**: CRUD operations, district filtering
- **AuditLogRepository**: Create, district filtering, entity filtering

### Projection Engine Tests (`test_projection_engine.py`)
- **Layer A**: Basic linear growth projections
- **Layer B**: Capital trigger detection and cost application
- **Fiscal Cliff**: Deficit detection and solvency alerts
- **Compound Growth**: Accurate year-over-year calculations
- **Trigger Logic**: Threshold detection and one-time firing

### API Endpoint Tests (`test_api_endpoints.py`)
- **Health**: Database connectivity check
- **Districts**: CRUD operations via API
- **Fiscal Years**: Create, retrieve by district
- **Capital Triggers**: Create, retrieve pending triggers
- **CSV Import**: Template download, bulk import with validation
- **Projections**: Basic projection, database-integrated projection, scenario projection
- **Scenarios**: CRUD operations, projection from saved scenario

## Fixtures

Key pytest fixtures available in `conftest.py`:

- `test_db`: Fresh SQLite database for each test
- `client`: FastAPI test client with database override
- `sample_district`: Pre-created district for testing
- `sample_fiscal_year`: Single fiscal year record
- `sample_capital_trigger`: Single capital trigger
- `sample_scenario`: Pre-created scenario
- `multiple_fiscal_years`: 5 years of historical data (2015-2019)
- `multiple_capital_triggers`: 5 triggers at different population thresholds

## Test Database

Tests use a separate SQLite database (`test_mgspe.db`) that is created fresh for each test function and dropped after completion. This ensures test isolation and prevents test pollution.

## Best Practices

1. **Test Isolation**: Each test is independent and doesn't rely on other tests
2. **Fixtures**: Use fixtures for common test data setup
3. **Assertions**: Clear, specific assertions that test one thing
4. **Coverage**: Aim for >80% code coverage
5. **Performance**: Keep tests fast; use markers for slow tests

## CI/CD Integration

Tests can be run in CI/CD pipelines:

```yaml
# Example GitHub Actions workflow
- name: Run tests
  run: pytest --cov=app --cov-report=xml
  
- name: Upload coverage
  uses: codecov/codecov-action@v3
  with:
    file: ./coverage.xml
```

## Troubleshooting

### Import Errors
Ensure `PYTHONPATH` includes backend directory:
```bash
$env:PYTHONPATH="C:\MGSPE\backend"
pytest
```

### Database Locked
If tests fail with "database is locked", ensure:
1. No other processes are using test database
2. Tests properly close database connections
3. Use `scope="function"` for test_db fixture

### Fixture Not Found
Verify fixture is defined in `conftest.py` or imported correctly in test file.
