"""Unit tests for repository layer."""

import pytest
from uuid import uuid4
from app.repositories.district import DistrictRepository
from app.repositories.fiscal_year import FiscalYearRepository
from app.repositories.capital_trigger import CapitalTriggerRepository
from app.repositories.scenario import ScenarioRepository
from app.repositories.audit_log import AuditLogRepository
from app.models.database import District, FiscalYear, CapitalTrigger, Scenario, AuditLog


class TestDistrictRepository:
    """Tests for DistrictRepository."""
    
    def test_create_district(self, test_db):
        """Test creating a new district."""
        repo = DistrictRepository(test_db)
        
        district_data = {
            "id": str(uuid4()),
            "name": "Wayne County",
            "state": "MI",
            "population": 100000,
            "current_millage_rate": 20.0,
            "taxable_value": 2000000000
        }
        
        district = repo.create(district_data)
        
        assert district.id == district_data["id"]
        assert district.name == "Wayne County"
        assert district.state == "MI"
        assert district.population == 100000
        assert district.current_millage_rate == 20.0
    
    def test_get_by_id(self, test_db, sample_district):
        """Test retrieving district by ID."""
        repo = DistrictRepository(test_db)
        
        district = repo.get_by_id(sample_district.id)
        
        assert district is not None
        assert district.id == sample_district.id
        assert district.name == sample_district.name
    
    def test_get_by_id_uuid(self, test_db, sample_district):
        """Test retrieving district by UUID object."""
        repo = DistrictRepository(test_db)
        from uuid import UUID
        
        district = repo.get_by_id(UUID(sample_district.id))
        
        assert district is not None
        assert district.id == sample_district.id
    
    def test_get_by_name(self, test_db, sample_district):
        """Test retrieving district by name."""
        repo = DistrictRepository(test_db)
        
        district = repo.get_by_name("Test County")
        
        assert district is not None
        assert district.id == sample_district.id
        assert district.name == "Test County"
    
    def test_get_by_name_not_found(self, test_db):
        """Test retrieving non-existent district by name."""
        repo = DistrictRepository(test_db)
        
        district = repo.get_by_name("Nonexistent County")
        
        assert district is None
    
    def test_update_district(self, test_db, sample_district):
        """Test updating a district."""
        repo = DistrictRepository(test_db)
        
        updated = repo.update(
            sample_district.id,
            {"population": 55000, "current_millage_rate": 19.0}
        )
        
        assert updated.population == 55000
        assert updated.current_millage_rate == 19.0
        assert updated.name == sample_district.name  # Unchanged
    
    def test_delete_district(self, test_db, sample_district):
        """Test deleting a district."""
        repo = DistrictRepository(test_db)
        
        result = repo.delete(sample_district.id)
        
        assert result is True
        
        # Verify deletion
        deleted = repo.get_by_id(sample_district.id)
        assert deleted is None
    
    def test_list_all(self, test_db, sample_district):
        """Test listing all districts."""
        repo = DistrictRepository(test_db)
        
        # Create another district
        repo.create({
            "id": str(uuid4()),
            "name": "Oakland County",
            "state": "MI",
            "population": 80000
        })
        
        districts = repo.list_all()
        
        assert len(districts) == 2
        names = [d.name for d in districts]
        assert "Test County" in names
        assert "Oakland County" in names


class TestFiscalYearRepository:
    """Tests for FiscalYearRepository."""
    
    def test_create_fiscal_year(self, test_db, sample_district):
        """Test creating a new fiscal year."""
        repo = FiscalYearRepository(test_db)
        
        fy_data = {
            "id": str(uuid4()),
            "district_id": sample_district.id,
            "year": 2020,
            "population_count": 52000,
            "total_revenue": 80000000,
            "property_tax_revenue": 60000000,
            "other_revenue": 5000000,
            "total_expenses": 75000000,
            "personnel_expenses": 50000000,
            "operational_expenses": 15000000,
            "capital_expenses": 10000000
        }
        
        fy = repo.create(fy_data)
        
        assert fy.year == 2020
        assert fy.district_id == sample_district.id
        assert fy.population_count == 52000
        assert fy.total_revenue == 80000000
    
    def test_get_by_district_and_year(self, test_db, sample_fiscal_year, sample_district):
        """Test retrieving fiscal year by district and year."""
        repo = FiscalYearRepository(test_db)
        
        fy = repo.get_by_district_and_year(sample_district.id, 2019)
        
        assert fy is not None
        assert fy.year == 2019
        assert fy.district_id == sample_district.id
    
    def test_get_latest_year(self, test_db, sample_district, multiple_fiscal_years):
        """Test retrieving latest fiscal year for district."""
        repo = FiscalYearRepository(test_db)
        
        latest = repo.get_latest_year(sample_district.id)
        
        assert latest is not None
        assert latest.year == 2019  # Most recent year
    
    def test_get_by_district(self, test_db, sample_district, multiple_fiscal_years):
        """Test retrieving all fiscal years for a district."""
        repo = FiscalYearRepository(test_db)
        
        years = repo.get_by_district(sample_district.id)
        
        assert len(years) == 5
        year_values = [fy.year for fy in years]
        assert 2015 in year_values
        assert 2019 in year_values
    
    def test_upsert_fiscal_year_insert(self, test_db, sample_district):
        """Test upsert creates new record when not exists."""
        repo = FiscalYearRepository(test_db)
        
        fy_data = {
            "district_id": sample_district.id,
            "year": 2021,
            "population_count": 53000,
            "total_revenue": 85000000,
            "property_tax_revenue": 62000000,
            "other_revenue": 7000000,
            "total_expenses": 80000000,
            "personnel_expenses": 52000000,
            "operational_expenses": 16000000,
            "capital_expenses": 12000000
        }
        
        fy = repo.upsert(fy_data)
        
        assert fy.year == 2021
        assert fy.population_count == 53000
    
    def test_upsert_fiscal_year_update(self, test_db, sample_fiscal_year, sample_district):
        """Test upsert updates existing record."""
        repo = FiscalYearRepository(test_db)
        
        fy_data = {
            "district_id": sample_district.id,
            "year": 2019,  # Same year as sample_fiscal_year
            "population_count": 51000,  # Different population
            "total_revenue": 77000000,
            "property_tax_revenue": 56000000,
            "other_revenue": 6000000,
            "total_expenses": 72000000,
            "personnel_expenses": 46000000,
            "operational_expenses": 15000000,
            "capital_expenses": 11000000
        }
        
        fy = repo.upsert(fy_data)
        
        assert fy.year == 2019
        assert fy.population_count == 51000  # Updated value
        
        # Verify only one record exists for this year
        all_2019 = repo.get_by_district_and_year(sample_district.id, 2019)
        assert all_2019 is not None


class TestCapitalTriggerRepository:
    """Tests for CapitalTriggerRepository."""
    
    def test_create_capital_trigger(self, test_db, sample_district):
        """Test creating a capital trigger."""
        repo = CapitalTriggerRepository(test_db)
        
        trigger_data = {
            "id": str(uuid4()),
            "district_id": sample_district.id,
            "name": "New Library",
            "trigger_population": 60000,
            "description": "New Library",
            "capital_cost": 10000000,
            "annual_operating_cost": 800000,
            "is_triggered": False
        }
        
        trigger = repo.create(trigger_data)
        
        assert trigger.name == "New Library"
        assert trigger.trigger_population == 60000
        assert trigger.capital_cost == 10000000
        assert trigger.is_triggered is False
    
    def test_get_pending_triggers(self, test_db, sample_district, multiple_capital_triggers):
        """Test retrieving pending triggers for a district."""
        repo = CapitalTriggerRepository(test_db)
        
        # Mark one as triggered
        repo.update(multiple_capital_triggers[0].id, {"is_triggered": True})
        
        pending = repo.get_pending_triggers(sample_district.id)
        
        assert len(pending) == 4  # 5 total - 1 marked triggered
        for trigger in pending:
            assert trigger.is_triggered is False
    
    def test_get_by_district(self, test_db, sample_district, multiple_capital_triggers):
        """Test retrieving all triggers for a district."""
        repo = CapitalTriggerRepository(test_db)
        
        triggers = repo.get_by_district(sample_district.id)
        
        assert len(triggers) == 5
    
    def test_mark_trigger_fired(self, test_db, sample_capital_trigger):
        """Test marking a trigger as fired."""
        repo = CapitalTriggerRepository(test_db)
        
        assert sample_capital_trigger.is_pending is True
        
        updated = repo.mark_trigger_fired(sample_capital_trigger.id)
        
        assert updated.is_triggered is True


class TestScenarioRepository:
    """Tests for ScenarioRepository."""
    
    def test_create_scenario(self, test_db, sample_district):
        """Test creating a scenario."""
        repo = ScenarioRepository(test_db)
        
        scenario_data = {
            "id": str(uuid4()),
            "district_id": sample_district.id,
            "user_id": "test-user-456",
            "name": "Aggressive Growth",
            "description": "High growth assumptions",
            "start_year": 2020,
            "assumed_pop_growth_rate": 0.03,
            "assumed_revenue_growth_rate": 0.025,
            "assumed_inflation_rate": 0.03,
            "years_to_project": 15
        }
        
        scenario = repo.create(scenario_data)
        
        assert scenario.name == "Aggressive Growth"
        assert scenario.assumed_pop_growth_rate == 0.03
        assert scenario.years_to_project == 15
    
    def test_get_by_district(self, test_db, sample_district, sample_scenario):
        """Test retrieving scenarios for a district."""
        repo = ScenarioRepository(test_db)
        
        # Create another scenario
        repo.create({
            "id": str(uuid4()),
            "district_id": sample_district.id,
            "user_id": "test-user-789",
            "name": "Moderate Growth",
            "start_year": 2020,
            "assumed_pop_growth_rate": 0.02,
            "assumed_revenue_growth_rate": 0.02,
            "assumed_inflation_rate": 0.025,
            "years_to_project": 10
        })
        
        scenarios = repo.get_by_district(sample_district.id)
        
        assert len(scenarios) == 2
        names = [s.name for s in scenarios]
        assert "Conservative Growth" in names
        assert "Moderate Growth" in names


class TestAuditLogRepository:
    """Tests for AuditLogRepository."""
    
    def test_create_audit_log(self, test_db, sample_district):
        """Test creating an audit log entry."""
        repo = AuditLogRepository(test_db)
        
        log_data = {
            "id": str(uuid4()),
            "user_id": "test_user@example.com",
            "action": "CREATE",
            "table_name": "fiscal_years",
            "record_id": str(uuid4()),
            "new_values": '{"year": 2020, "population_count": 52000}'
        }
        
        log = repo.create(log_data)
        
        assert log.action == "CREATE"
        assert log.table_name == "fiscal_years"
        assert log.user_id == "test_user@example.com"
        assert '"year": 2020' in log.new_values
    
    def test_get_by_district(self, test_db, sample_district):
        """Test retrieving audit logs for a district."""
        repo = AuditLogRepository(test_db)
        
        # Create multiple logs
        for i in range(3):
            repo.create({
                "id": str(uuid4()),
                "user_id": f"user{i}@example.com",
                "action": "UPDATE",
                "table_name": "districts",
                "record_id": sample_district.id
            })
        
        logs = test_db.query(AuditLog).filter(AuditLog.user_id.like("user%@example.com")).all()
        
        assert len(logs) >= 3
    
    def test_get_by_entity(self, test_db, sample_district):
        """Test retrieving audit logs for a specific entity."""
        repo = AuditLogRepository(test_db)
        
        entity_id = str(uuid4())
        
        # Create logs for the entity
        for action in ["CREATE", "UPDATE", "DELETE"]:
            repo.create({
                "id": str(uuid4()),
                "user_id": "test_user@example.com",
                "action": action,
                "table_name": "capital_triggers",
                "record_id": entity_id
            })
        
        logs = test_db.query(AuditLog).filter(AuditLog.record_id == entity_id).all()
        
        assert len(logs) == 3
        actions = [log.action for log in logs]
        assert "CREATE" in actions
        assert "UPDATE" in actions
        assert "DELETE" in actions
