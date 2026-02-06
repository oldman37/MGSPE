"""Integration tests for API endpoints."""

import pytest
import io
from uuid import uuid4


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check(self, client):
        """Test basic health check."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["database"] == "connected"


class TestDistrictEndpoints:
    """Tests for district API endpoints."""
    
    def test_create_district(self, client):
        """Test creating a district via API."""
        district_data = {
            "name": "API Test County",
            "state": "MI",
            "population": 60000,
            "current_millage_rate": 19.0,
            "taxable_value": 1800000000
        }
        
        response = client.post("/api/v1/districts/", json=district_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "API Test County"
        assert data["state"] == "MI"
        assert "id" in data
    
    def test_get_district(self, client, sample_district):
        """Test retrieving a district."""
        response = client.get(f"/api/v1/districts/{sample_district.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_district.id
        assert data["name"] == sample_district.name
    
    def test_get_district_not_found(self, client):
        """Test retrieving non-existent district."""
        fake_id = str(uuid4())
        response = client.get(f"/api/v1/districts/{fake_id}")
        
        assert response.status_code == 404
    
    def test_list_districts(self, client, sample_district):
        """Test listing all districts."""
        response = client.get("/api/v1/districts/")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(d["id"] == sample_district.id for d in data)
    
    def test_update_district(self, client, sample_district):
        """Test updating a district."""
        update_data = {"population": 65000}
        
        response = client.put(
            f"/api/v1/districts/{sample_district.id}",
            json=update_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["population"] == 65000
    
    def test_delete_district(self, client, sample_district):
        """Test deleting a district."""
        response = client.delete(f"/api/v1/districts/{sample_district.id}")
        
        assert response.status_code == 200
        
        # Verify deletion
        get_response = client.get(f"/api/v1/districts/{sample_district.id}")
        assert get_response.status_code == 404


class TestFiscalYearEndpoints:
    """Tests for fiscal year API endpoints."""
    
    def test_create_fiscal_year(self, client, sample_district):
        """Test creating a fiscal year via API."""
        fy_data = {
            "district_id": sample_district.id,
            "year": 2020,
            "population": 52000,
            "total_revenue": 80000000,
            "property_tax_revenue": 60000000,
            "state_aid": 15000000,
            "other_revenue": 5000000,
            "total_expenses": 75000000,
            "personnel_costs": 50000000,
            "operations_maintenance": 15000000,
            "debt_service": 5000000,
            "other_expenses": 5000000,
            "net_position": 5000000
        }
        
        response = client.post("/api/v1/fiscal-years/", json=fy_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["year"] == 2020
        assert data["district_id"] == sample_district.id
    
    def test_get_fiscal_years_by_district(self, client, sample_district, multiple_fiscal_years):
        """Test retrieving fiscal years for a district."""
        response = client.get(f"/api/v1/fiscal-years/district/{sample_district.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5
        years = [fy["year"] for fy in data]
        assert 2015 in years
        assert 2019 in years


class TestCapitalTriggerEndpoints:
    """Tests for capital trigger API endpoints."""
    
    def test_create_capital_trigger(self, client, sample_district):
        """Test creating a capital trigger via API."""
        trigger_data = {
            "district_id": sample_district.id,
            "trigger_type": "population",
            "population_threshold": 65000,
            "description": "API Test Trigger",
            "capital_cost": 15000000,
            "annual_operating_cost": 1200000,
            "is_pending": True
        }
        
        response = client.post("/api/v1/capital-triggers/", json=trigger_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["description"] == "API Test Trigger"
        assert data["population_threshold"] == 65000
    
    def test_get_pending_triggers(self, client, sample_district, multiple_capital_triggers):
        """Test retrieving pending triggers."""
        response = client.get(
            f"/api/v1/capital-triggers/district/{sample_district.id}/pending"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 5
        for trigger in data:
            assert trigger["is_pending"] is True


class TestCSVImportEndpoints:
    """Tests for CSV import endpoints."""
    
    def test_download_template(self, client):
        """Test downloading CSV template."""
        response = client.get("/api/v1/import/template/fiscal-data")
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/csv; charset=utf-8"
        assert "attachment" in response.headers["content-disposition"]
        
        # Verify CSV content
        content = response.text
        assert "district_id" in content
        assert "year" in content
        assert "population" in content
    
    def test_import_csv(self, client, sample_district):
        """Test importing fiscal data from CSV."""
        csv_content = f"""district_id,year,population,total_revenue,property_tax_revenue,state_aid,other_revenue,total_expenses,personnel_costs,operations_maintenance,debt_service,other_expenses,net_position
{sample_district.id},2020,52000,80000000,60000000,15000000,5000000,75000000,50000000,15000000,5000000,5000000,5000000
{sample_district.id},2021,53000,82000000,61000000,15500000,5500000,77000000,51000000,15500000,5200000,5300000,5000000
"""
        
        files = {"file": ("test_data.csv", io.BytesIO(csv_content.encode()), "text/csv")}
        
        response = client.post(
            f"/api/v1/import/fiscal-data?district_id={sample_district.id}&overwrite=true",
            files=files
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_rows"] == 2
        assert data["imported_count"] == 2
        assert data["skipped_count"] == 0
        assert len(data["errors"]) == 0


class TestProjectionEndpoints:
    """Tests for projection API endpoints."""
    
    def test_basic_projection(self, client):
        """Test basic projection endpoint."""
        request_data = {
            "district_name": "Test Projection",
            "baseline": {
                "year": 2019,
                "population": 50000,
                "total_revenue": 75000000,
                "property_tax_revenue": 55000000,
                "state_aid": 15000000,
                "other_revenue": 5000000,
                "total_expenses": 70000000,
                "personnel_costs": 45000000,
                "operations_maintenance": 15000000,
                "debt_service": 5000000,
                "other_expenses": 5000000,
                "net_position": 5000000,
                "current_millage_rate": 18.5,
                "taxable_value": 1500000000
            },
            "assumptions": {
                "population_growth_rate": 0.02,
                "revenue_growth_rate": 0.02,
                "expense_inflation_rate": 0.03,
                "years_to_project": 5
            },
            "capital_triggers": []
        }
        
        response = client.post("/api/v1/projections/project", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["district_name"] == "Test Projection"
        assert len(data["yearly_projections"]) == 5
        assert data["yearly_projections"][0]["year"] == 2020
    
    def test_projection_from_database(
        self, 
        client, 
        sample_district, 
        multiple_fiscal_years,
        multiple_capital_triggers
    ):
        """Test database-integrated projection endpoint."""
        request_data = {
            "district_id": sample_district.id,
            "assumptions": {
                "population_growth_rate": 0.025,
                "revenue_growth_rate": 0.02,
                "expense_inflation_rate": 0.03,
                "years_to_project": 10
            }
        }
        
        response = client.post(
            "/api/v1/projections/project-from-db",
            json=request_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["district_name"] == sample_district.name
        
        # Should use 2019 as baseline (latest fiscal year)
        assert data["yearly_projections"][0]["year"] == 2020
        
        # Should have triggers
        assert len(data["fired_triggers"]) > 0
    
    def test_projection_from_database_not_found(self, client):
        """Test projection with non-existent district."""
        fake_id = str(uuid4())
        request_data = {
            "district_id": fake_id,
            "assumptions": {
                "population_growth_rate": 0.02,
                "revenue_growth_rate": 0.02,
                "expense_inflation_rate": 0.03,
                "years_to_project": 5
            }
        }
        
        response = client.post(
            "/api/v1/projections/project-from-db",
            json=request_data
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestScenarioEndpoints:
    """Tests for scenario API endpoints."""
    
    def test_create_scenario(self, client, sample_district):
        """Test creating a scenario."""
        scenario_data = {
            "district_id": sample_district.id,
            "name": "API Test Scenario",
            "description": "Test scenario from API",
            "base_year": 2020,
            "population_growth_rate": 0.025,
            "revenue_growth_rate": 0.02,
            "expense_inflation_rate": 0.03,
            "years_to_project": 10
        }
        
        response = client.post("/api/v1/scenarios/", json=scenario_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "API Test Scenario"
        assert data["district_id"] == sample_district.id
    
    def test_get_scenarios_by_district(self, client, sample_district, sample_scenario):
        """Test retrieving scenarios for a district."""
        response = client.get(f"/api/v1/scenarios/district/{sample_district.id}")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(s["id"] == sample_scenario.id for s in data)
    
    def test_projection_from_scenario(
        self,
        client,
        sample_district,
        sample_scenario,
        multiple_fiscal_years,
        multiple_capital_triggers
    ):
        """Test running projection from saved scenario."""
        request_data = {
            "scenario_id": sample_scenario.id
        }
        
        response = client.post(
            "/api/v1/projections/project-from-scenario",
            json=request_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["district_name"] == sample_district.name
        
        # Verify scenario assumptions were used
        assert len(data["yearly_projections"]) == sample_scenario.years_to_project
