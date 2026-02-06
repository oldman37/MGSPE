"""Test script for MGSPE API"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n1. Testing /health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"   ✓ Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        return False

def test_root():
    """Test root endpoint"""
    print("\n2. Testing / (root) endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"   ✓ Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        return False

def test_projection():
    """Test projection endpoint"""
    print("\n3. Testing /api/v1/projections/project endpoint...")
    
    test_data = {
        "district_id": 1,
        "start_year": 2026,
        "years_to_project": 10,
        "current_population": 50000,
        "current_revenue": "25000000",
        "current_expenses": "24000000",
        "total_assessed_value": "1000000000",
        "current_millage_rate": "25.0",
        "assumptions": {
            "population_growth_rate": 0.025,
            "expense_inflation_rate": 0.03,
            "revenue_growth_rate": 0.02
        }
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/projections/project",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"   ✓ Status: {response.status_code}")
        result = response.json()
        print(f"   Fiscal Cliff Year: {result.get('fiscal_cliff_year', 'N/A')}")
        print(f"   Total Projections: {len(result.get('projections', []))} years")
        return True
    except Exception as e:
        print(f"   ✗ Failed: {e}")
        return False

if __name__ == "__main__":
    print("=== Testing MGSPE API ===")
    print("Make sure the server is running on http://localhost:8000")
    
    time.sleep(1)
    
    results = []
    results.append(test_health())
    results.append(test_root())
    results.append(test_projection())
    
    print(f"\n=== Results: {sum(results)}/{len(results)} tests passed ===")
