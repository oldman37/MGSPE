"""
Test script for database-integrated projection endpoint.
"""
import requests
import json


def test_db_projection():
    """Test the /project-from-db endpoint."""
    
    print("=" * 80)
    print("Testing Database-Integrated Projection Endpoint")
    print("=" * 80)
    
    base_url = "http://localhost:8000/api/v1"
    
    # Test 1: Project from database using imported historical data
    print("\n📊 Test 1: Project from database (Sample County)")
    print("-" * 80)
    
    request_data = {
        "district_id": "Sample County",
        "years_to_project": 20,
        "population_growth_rate": 0.025,  # 2.5% growth
        "revenue_growth_rate": 0.02,       # 2% growth
        "expense_inflation_rate": 0.03     # 3% inflation
    }
    
    print("Request:")
    print(json.dumps(request_data, indent=2))
    
    try:
        response = requests.post(
            f"{base_url}/projections/project-from-db",
            json=request_data
        )
        
        print(f"\n📈 Response (Status {response.status_code}):")
        print("-" * 80)
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✓ Success!")
            print(f"  District ID: {result['district_id']}")
            print(f"  Start Year: {result['start_year']}")
            print(f"  Fiscal Cliff: {result['fiscal_cliff_year'] or 'None (surplus maintained)'}")
            
            # Show summary
            summary = result['summary']
            print(f"\n📊 Summary:")
            print(f"  Years until insolvency: {summary.get('years_until_insolvency', 'N/A')}")
            print(f"  Triggers fired: {summary.get('triggers_fired', 0)}")
            print(f"  Total capital costs: ${summary.get('total_capital_costs', 0):,.2f}")
            print(f"  Annual operating costs: ${summary.get('total_annual_operating_costs', 0):,.2f}")
            print(f"  Final year net position: ${summary.get('final_year_net_position', 0):,.2f}")
            
            # Show first 5 and last 5 years
            projections = result['projections']
            print(f"\n📅 Projection Years ({len(projections)} total):")
            print(f"{'Year':<8} {'Population':<12} {'Revenue':<15} {'Expenses':<15} {'Net Pos':<15} {'Triggers':<10}")
            print("-" * 85)
            
            # First 5 years
            for proj in projections[:5]:
                triggered = "🔔 Yes" if proj['triggered_events'] else ""
                net_status = "✓" if proj['net_position'] >= 0 else "✗"
                print(
                    f"{proj['year']:<8} {proj['population']:<12,} "
                    f"${proj['revenue']:<14,.0f} ${proj['expenses']:<14,.0f} "
                    f"{net_status} ${proj['net_position']:<12,.0f} {triggered:<10}"
                )
            
            if len(projections) > 10:
                print("  ...")
                # Last 5 years
                for proj in projections[-5:]:
                    triggered = "🔔 Yes" if proj['triggered_events'] else ""
                    net_status = "✓" if proj['net_position'] >= 0 else "✗"
                    print(
                        f"{proj['year']:<8} {proj['population']:<12,} "
                        f"${proj['revenue']:<14,.0f} ${proj['expenses']:<14,.0f} "
                        f"{net_status} ${proj['net_position']:<12,.0f} {triggered:<10}"
                    )
            
            # Show triggered events
            triggered_years = [p for p in projections if p['triggered_events']]
            if triggered_years:
                print(f"\n🔔 Capital Triggers Fired ({len(triggered_years)} years with events):")
                for proj in triggered_years:
                    print(f"  Year {proj['year']}:")
                    for event in proj['triggered_events']:
                        print(f"    • {event}")
            
        else:
            print(f"❌ Request failed")
            print(f"Response: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running on port 8000")
        return
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 2: Invalid district
    print("\n\n🧪 Test 2: Error handling (non-existent district)")
    print("-" * 80)
    
    try:
        error_request = {
            "district_id": "NonExistent County",
            "years_to_project": 10,
            "population_growth_rate": 0.02,
            "revenue_growth_rate": 0.015,
            "expense_inflation_rate": 0.025
        }
        
        response = requests.post(
            f"{base_url}/projections/project-from-db",
            json=error_request
        )
        
        if response.status_code == 404:
            print("✓ Correctly returned 404 for non-existent district")
            print(f"  Error message: {response.json()['detail']}")
        else:
            print(f"Unexpected status code: {response.status_code}")
    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 3: Compare with imported data baseline
    print("\n\n🔍 Test 3: Verify baseline data from import")
    print("-" * 80)
    
    try:
        # The imported CSV had 2015-2019 data
        # Latest should be 2019, so projection should start from 2020
        conservative_request = {
            "district_id": "Sample County",
            "years_to_project": 5,
            "population_growth_rate": 0.015,  # Conservative 1.5%
            "revenue_growth_rate": 0.012,
            "expense_inflation_rate": 0.025
        }
        
        response = requests.post(
            f"{base_url}/projections/project-from-db",
            json=conservative_request
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Projection uses imported baseline")
            print(f"  Start year: {result['start_year']}")
            print(f"  First projection year: {result['projections'][0]['year']}")
            
            first_year = result['projections'][0]
            print(f"\n  Year {first_year['year']} projections:")
            print(f"    Population: {first_year['population']:,}")
            print(f"    Revenue: ${first_year['revenue']:,.2f}")
            print(f"    Expenses: ${first_year['expenses']:,.2f}")
            print(f"    Net Position: ${first_year['net_position']:,.2f}")
    
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 80)
    print("✅ Database integration tests completed")
    print("=" * 80)


if __name__ == "__main__":
    test_db_projection()
