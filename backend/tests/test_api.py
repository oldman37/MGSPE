"""Integration tests for the API endpoints."""
import pytest
from fastapi.testclient import TestClient
from decimal import Decimal
from app.main import app

client = TestClient(app)


class TestProjectionAPI:
    """Test the /api/v1/projections/project endpoint."""
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/api/v1/projections/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_valid_projection_request(self):
        """Test a valid projection request."""
        payload = {
            "district_id": 1,
            "start_year": 2026,
            "years_to_project": 5,
            "current_population": 50000,
            "current_revenue": "25000000",
            "current_expenses": "24000000",
            "total_assessed_value": "1000000000",
            "current_millage_rate": "25.0",
            "assumptions": {
                "population_growth_rate": 0.02,
                "expense_inflation_rate": 0.03,
                "revenue_growth_rate": 0.015
            }
        }
        
        response = client.post("/api/v1/projections/project", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        assert data["district_id"] == 1
        assert data["start_year"] == 2026
        assert len(data["projections"]) == 5
        assert "summary" in data
    
    def test_invalid_growth_rate(self):
        """Test that invalid growth rates are rejected."""
        payload = {
            "district_id": 1,
            "start_year": 2026,
            "years_to_project": 5,
            "assumptions": {
                "population_growth_rate": 0.50,  # 50% - Invalid!
                "expense_inflation_rate": 0.03,
                "revenue_growth_rate": 0.015
            }
        }
        
        response = client.post("/api/v1/projections/project", json=payload)
        assert response.status_code == 422  # Validation error
    
    def test_missing_required_fields(self):
        """Test that missing required fields are caught."""
        payload = {
            "district_id": 1,
            # Missing start_year and other required fields
            "assumptions": {
                "population_growth_rate": 0.02,
                "expense_inflation_rate": 0.03,
                "revenue_growth_rate": 0.015
            }
        }
        
        response = client.post("/api/v1/projections/project", json=payload)
        assert response.status_code == 422
    
    def test_projection_creates_fiscal_cliff(self):
        """Test scenario that creates a fiscal cliff."""
        payload = {
            "district_id": 1,
            "start_year": 2026,
            "years_to_project": 10,
            "current_population": 50000,
            "current_revenue": "25000000",
            "current_expenses": "24000000",
            "total_assessed_value": "1000000000",
            "current_millage_rate": "25.0",
            "assumptions": {
                "population_growth_rate": 0.02,
                "expense_inflation_rate": 0.05,  # High inflation
                "revenue_growth_rate": 0.01     # Low revenue growth
            }
        }
        
        response = client.post("/api/v1/projections/project", json=payload)
        assert response.status_code == 200
        
        data = response.json()
        
        # Should detect a fiscal cliff
        assert data["fiscal_cliff_year"] is not None
        
        # Find the deficit year
        deficit_found = False
        for projection in data["projections"]:
            if float(projection["net_position"]) < 0:
                deficit_found = True
                assert projection["solvency_alert"]["status"] == "DEFICIT"
                assert projection["solvency_alert"]["required_tax_hike_percent"] is not None
                break
        
        assert deficit_found, "Expected to find at least one deficit year"


class TestRootEndpoints:
    """Test root-level endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint returns API information."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
    
    def test_global_health_endpoint(self):
        """Test global health check."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
