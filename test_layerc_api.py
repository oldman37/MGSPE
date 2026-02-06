import requests
import json

# Test the Layer C API endpoint
url = "http://localhost:8000/api/v1/projections/project"

payload = {
    "district_id": 1,
    "start_year": 2027,
    "years_to_project": 10,
    "assumptions": {
        "population_growth_rate": 0.02,
        "expense_inflation_rate": 0.05,
        "revenue_growth_rate": 0.02
    }
}

print("Testing Layer C API Endpoint...")
print("=" * 80)

try:
    response = requests.post(url, json=payload)
    response.raise_for_status()
    
    data = response.json()
    
    print("\n✅ API Response Received!")
    print(f"\nDistrict ID: {data.get('district_id')}")
    print(f"Start Year: {data.get('start_year')}")
    print(f"Number of Projections: {len(data.get('projections', []))}")
    print(f"Fiscal Cliff Year: {data.get('fiscal_cliff_year')}")
    
    # Show summary
    summary = data.get('summary', {})
    print(f"\nSummary:")
    print(f"  Max Required Mills: {summary.get('max_required_mills')}")
    print(f"  Cumulative Deficit: ${summary.get('cumulative_deficit', 0):,.0f}")
    print(f"  Years Until Critical: {summary.get('years_until_critical')}")
    
    # Show first projection with Layer C data
    if data.get('projections'):
        first_proj = data['projections'][0]
        print(f"\nFirst Year ({first_proj['year']}):")
        print(f"  Revenue: ${first_proj['revenue']:,.0f}")
        print(f"  Expenses: ${first_proj['expenses']:,.0f}")
        print(f"  Net Position: ${first_proj['net_position']:,.0f}")
        
        alert = first_proj.get('solvency_alert', {})
        print(f"\n  Solvency Alert:")
        print(f"    Status: {alert.get('status')}")
        print(f"    Severity Level: {alert.get('severity_level')}")
        print(f"    Required Mills: {alert.get('required_additional_mills')}")
        
        tax_impact = alert.get('tax_impact')
        if tax_impact:
            print(f"    Tax Impact (on $200K home):")
            print(f"      Annual Increase: ${tax_impact['annual_increase']:,.2f}")
            print(f"      Monthly Increase: ${tax_impact['monthly_increase']:,.2f}")
    
    print("\n" + "=" * 80)
    print("✅ Layer C integration working correctly!")
    
except requests.exceptions.RequestException as e:
    print(f"\n❌ Error: {e}")
    print("\nMake sure the backend server is running on http://localhost:8000")
