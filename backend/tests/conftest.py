"""Pytest configuration and fixtures for test suite."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from uuid import uuid4

from app.database import Base, get_db
from app.main import app
from app.models.database import District, FiscalYear, CapitalTrigger, Scenario


# Test database setup
TEST_DATABASE_URL = "sqlite:///./test_mgspe.db"


@pytest.fixture(scope="function")
def test_db():
    """Create a fresh test database for each test."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    
    try:
        yield db
    finally:
        db.close()
        # Drop all tables after test
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(test_db):
    """Create a test client with database dependency override."""
    def override_get_db():
        try:
            yield test_db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_district(test_db):
    """Create a sample district for testing."""
    district = District(
        id=str(uuid4()),
        name="Test County",
        state="MI",
        population=50000,  # Uses setter to populate population_count column
        total_assessed_property_value=1500000000,
        current_millage_rate=18.5
    )
    test_db.add(district)
    test_db.commit()
    test_db.refresh(district)
    return district


@pytest.fixture
def sample_fiscal_year(test_db, sample_district):
    """Create a sample fiscal year for testing."""
    fiscal_year = FiscalYear(
        id=str(uuid4()),
        district_id=sample_district.id,
        year=2019,
        population_count=50000,
        total_revenue=75000000,
        property_tax_revenue=55000000,
        sales_tax_revenue=15000000,
        other_revenue=5000000,
        total_expenses=70000000,
        personnel_expenses=45000000,
        operational_expenses=15000000,
        capital_expenses=10000000
    )
    test_db.add(fiscal_year)
    test_db.commit()
    test_db.refresh(fiscal_year)
    return fiscal_year


@pytest.fixture
def sample_capital_trigger(test_db, sample_district):
    """Create a sample capital trigger for testing."""
    trigger = CapitalTrigger(
        id=str(uuid4()),
        district_id=sample_district.id,
        name="Elementary School Expansion",
        trigger_population=55000,
        description="Elementary School Expansion",
        capital_cost=25000000,
        annual_operating_cost=2000000,
        is_triggered=False
    )
    test_db.add(trigger)
    test_db.commit()
    test_db.refresh(trigger)
    return trigger


@pytest.fixture
def sample_scenario(test_db, sample_district):
    """Create a sample scenario for testing."""
    scenario = Scenario(
        id=str(uuid4()),
        district_id=sample_district.id,
        user_id="test-user-123",
        name="Conservative Growth",
        description="Conservative assumptions for 10-year projection",
        start_year=2019,
        assumed_pop_growth_rate=0.015,
        assumed_revenue_growth_rate=0.02,
        assumed_inflation_rate=0.025,
        years_to_project=10
    )
    test_db.add(scenario)
    test_db.commit()
    test_db.refresh(scenario)
    return scenario


@pytest.fixture
def multiple_fiscal_years(test_db, sample_district):
    """Create multiple fiscal years for testing historical data."""
    years_data = []
    for year in range(2015, 2020):
        fy = FiscalYear(
            id=str(uuid4()),
            district_id=sample_district.id,
            year=year,
            population_count=47000 + (year - 2015) * 600,  # Growing population
            total_revenue=70000000 + (year - 2015) * 1000000,
            property_tax_revenue=52000000 + (year - 2015) * 750000,
            sales_tax_revenue=14000000 + (year - 2015) * 200000,
            other_revenue=4000000 + (year - 2015) * 50000,
            total_expenses=68000000 + (year - 2015) * 1200000,
            personnel_expenses=43000000 + (year - 2015) * 800000,
            operational_expenses=14000000 + (year - 2015) * 250000,
            capital_expenses=6000000 + (year - 2015) * 100000
        )
        test_db.add(fy)
        years_data.append(fy)
    
    test_db.commit()
    for fy in years_data:
        test_db.refresh(fy)
    
    return years_data


@pytest.fixture
def multiple_capital_triggers(test_db, sample_district):
    """Create multiple capital triggers at different thresholds."""
    triggers_data = [
        {
            "trigger_population": 55000,
            "name": "Elementary School Expansion",
            "description": "Elementary School Expansion",
            "capital_cost": 25000000,
            "annual_operating_cost": 2000000
        },
        {
            "trigger_population": 60000,
            "name": "New Fire Station",
            "description": "New Fire Station",
            "capital_cost": 8000000,
            "annual_operating_cost": 1500000
        },
        {
            "trigger_population": 65000,
            "name": "Middle School Renovation",
            "description": "Middle School Renovation",
            "capital_cost": 15000000,
            "annual_operating_cost": 1200000
        },
        {
            "trigger_population": 70000,
            "name": "Police Department Expansion",
            "description": "Police Department Expansion",
            "capital_cost": 12000000,
            "annual_operating_cost": 1800000
        },
        {
            "trigger_population": 75000,
            "name": "High School Addition",
            "description": "High School Addition",
            "capital_cost": 30000000,
            "annual_operating_cost": 2500000
        }
    ]
    
    triggers = []
    for trigger_data in triggers_data:
        trigger = CapitalTrigger(
            id=str(uuid4()),
            district_id=sample_district.id,
            name=trigger_data["name"],
            trigger_population=trigger_data["trigger_population"],
            description=trigger_data["description"],
            capital_cost=trigger_data["capital_cost"],
            annual_operating_cost=trigger_data["annual_operating_cost"],
            is_triggered=False
        )
        test_db.add(trigger)
        triggers.append(trigger)
    
    test_db.commit()
    for trigger in triggers:
        test_db.refresh(trigger)
    
    return triggers
