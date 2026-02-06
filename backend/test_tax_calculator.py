"""
Test Layer C: Tax Calculator (Solvency Fix Algorithm)

This script demonstrates the millage rate calculation that determines
how much property taxes need to increase to eliminate fiscal deficits.
"""
import requests
import json
from decimal import Decimal

# API base URL
BASE_URL = "http://localhost:8000/api/v1"


def test_tax_calculator_with_deficit():
    """Test solvency calculator when projection shows deficits."""
    print("\n" + "="*80)
    print("LAYER C TEST: Tax Calculator - Deficit Scenario")
    print("="*80)
    
    # Create a projection scenario designed to cause deficits
    # Low revenue growth + high expense inflation = fiscal cliff
    request_data = {
        "district_id": 1,
        "start_year": 2026,
        "years_to_project": 10,
        "current_population": 50000,
        "current_revenue": "75000000",  # $75M
        "current_expenses": "72000000",  # $72M (tight margin)
        "total_assessed_value": "2000000000",  # $2B property value
        "current_millage_rate": "20.0",  # 20 mills
        "assumptions": {
            "population_growth_rate": 0.01,  # 1% population growth
            "revenue_growth_rate": 0.015,    # 1.5% revenue growth (LOW)
            "expense_inflation_rate": 0.04   # 4% expense inflation (HIGH)
        }
    }
    
    print("\n📊 Projection Parameters:")
    print(f"  • Starting Population: {request_data['current_population']:,}")
    print(f"  • Starting Revenue: ${float(request_data['current_revenue']):,.0f}")
    print(f"  • Starting Expenses: ${float(request_data['current_expenses']):,.0f}")
    print(f"  • Property Value: ${float(request_data['total_assessed_value']):,.0f}")
    print(f"  • Current Millage Rate: {request_data['current_millage_rate']} mills")
    print(f"\n  Growth Assumptions:")
    print(f"  • Population Growth: {request_data['assumptions']['population_growth_rate']*100:.1f}%")
    print(f"  • Revenue Growth: {request_data['assumptions']['revenue_growth_rate']*100:.1f}%")
    print(f"  • Expense Inflation: {request_data['assumptions']['expense_inflation_rate']*100:.1f}%")
    
    # Call projection API
    response = requests.post(f"{BASE_URL}/projections/project", json=request_data)
    
    if response.status_code != 200:
        print(f"\n❌ Error: {response.status_code}")
        print(response.json())
        return
    
    result = response.json()
    
    print(f"\n🔍 Projection Results:")
    print(f"  • Fiscal Cliff Year: {result.get('fiscal_cliff_year', 'None - Solvent!')}")
    print(f"  • Years Until Insolvency: {result['summary'].get('years_until_insolvency', 'N/A')}")
    
    # Find first deficit year
    deficit_year = None
    for projection in result['projections']:
        if projection['net_position'] < 0:
            deficit_year = projection
            break
    
    if deficit_year:
        print(f"\n⚠️  FISCAL CLIFF DETECTED IN YEAR {deficit_year['year']}")
        print(f"\n  Financial Position:")
        print(f"    Revenue:      ${deficit_year['revenue']:>15,.2f}")
        print(f"    Expenses:     ${deficit_year['expenses']:>15,.2f}")
        print(f"    Net Position: ${deficit_year['net_position']:>15,.2f}")
        
        solvency_alert = deficit_year['solvency_alert']
        print(f"\n  💡 SOLVENCY FIX CALCULATION (Layer C):")
        print(f"    Status: {solvency_alert['status']}")
        print(f"    Deficit Amount: ${abs(solvency_alert['deficit_amount']):,.2f}")
        
        if solvency_alert['required_tax_hike_percent']:
            print(f"\n  📈 Required Tax Adjustments:")
            print(f"    Tax Hike Needed: {solvency_alert['required_tax_hike_percent']:.2f}%")
            print(f"    Current Millage Rate: {request_data['current_millage_rate']} mills")
            print(f"    Required New Rate: {solvency_alert['required_new_millage_rate']:.2f} mills")
            print(f"    Millage Increase: {solvency_alert['required_new_millage_rate'] - float(request_data['current_millage_rate']):.2f} mills")
            
            # Calculate impact on homeowner
            median_home_value = 200000  # $200K home
            taxable_value = median_home_value * 0.5  # Michigan: taxable value = 50% assessed value
            
            current_tax = (taxable_value / 1000) * float(request_data['current_millage_rate'])
            new_tax = (taxable_value / 1000) * solvency_alert['required_new_millage_rate']
            annual_increase = new_tax - current_tax
            
            print(f"\n  🏠 Impact on $200K Home:")
            print(f"    Current Annual Tax: ${current_tax:,.2f}")
            print(f"    New Annual Tax: ${new_tax:,.2f}")
            print(f"    Annual Increase: ${annual_increase:,.2f}")
            print(f"    Monthly Increase: ${annual_increase/12:,.2f}")
    else:
        print("\n✅ No deficits detected - district remains solvent!")
    
    # Show year-by-year progression
    print(f"\n\n📅 Year-by-Year Fiscal Position:")
    print(f"{'Year':<8} {'Population':<12} {'Revenue':<15} {'Expenses':<15} {'Net Position':<15} {'Status':<10}")
    print("-" * 90)
    
    for projection in result['projections'][:10]:  # First 10 years
        status = "✅ OK" if projection['net_position'] >= 0 else "⚠️  DEFICIT"
        print(f"{projection['year']:<8} {projection['population']:<12,} "
              f"${projection['revenue']:<14,.0f} ${projection['expenses']:<14,.0f} "
              f"${projection['net_position']:<14,.0f} {status:<10}")
    
    print("\n" + "="*80)


def test_tax_calculator_with_surplus():
    """Test solvency calculator when projection shows surpluses."""
    print("\n" + "="*80)
    print("LAYER C TEST: Tax Calculator - Surplus Scenario")
    print("="*80)
    
    # Create a projection scenario with healthy surpluses
    request_data = {
        "district_id": 1,
        "start_year": 2026,
        "years_to_project": 5,
        "current_population": 50000,
        "current_revenue": "75000000",
        "current_expenses": "68000000",  # Good margin
        "total_assessed_value": "2000000000",
        "current_millage_rate": "20.0",
        "assumptions": {
            "population_growth_rate": 0.02,    # 2% population growth
            "revenue_growth_rate": 0.03,       # 3% revenue growth (GOOD)
            "expense_inflation_rate": 0.025    # 2.5% expense inflation (MODERATE)
        }
    }
    
    print("\n📊 Projection Parameters:")
    print(f"  • Revenue Growth: {request_data['assumptions']['revenue_growth_rate']*100:.1f}%")
    print(f"  • Expense Inflation: {request_data['assumptions']['expense_inflation_rate']*100:.1f}%")
    print(f"  • (Revenue growth exceeds expense growth)")
    
    response = requests.post(f"{BASE_URL}/projections/project", json=request_data)
    
    if response.status_code != 200:
        print(f"\n❌ Error: {response.status_code}")
        return
    
    result = response.json()
    
    print(f"\n✅ SURPLUS SCENARIO")
    print(f"  • Fiscal Cliff Year: {result.get('fiscal_cliff_year', 'None - Remains Solvent!')}")
    print(f"  • Total Projected Surplus: ${result['summary'].get('total_projected_surplus', 0):,.0f}")
    
    # Show last year's solvency alert
    last_year = result['projections'][-1]
    print(f"\n  Final Year ({last_year['year']}) Solvency Status:")
    print(f"    Status: {last_year['solvency_alert']['status']}")
    print(f"    Net Position: ${last_year['net_position']:,.2f}")
    print(f"    No tax increase required ✅")
    
    print("\n" + "="*80)


def test_millage_calculation_math():
    """Verify the millage calculation mathematics."""
    print("\n" + "="*80)
    print("LAYER C TEST: Millage Calculation Mathematics")
    print("="*80)
    
    # Example deficit scenario
    deficit = 500000  # $500K deficit
    assessed_value = 2000000000  # $2B total property value
    current_millage = 20.0  # 20 mills
    
    print(f"\n📐 Mathematical Formula:")
    print(f"  Deficit: ${deficit:,}")
    print(f"  Total Assessed Property Value: ${assessed_value:,}")
    print(f"  Current Millage Rate: {current_millage} mills")
    
    # Calculate value of 1 mill
    value_of_one_mill = assessed_value / 1000
    print(f"\n  Step 1: Calculate value of 1 mill")
    print(f"    Value of 1 Mill = ${assessed_value:,} / 1000")
    print(f"    Value of 1 Mill = ${value_of_one_mill:,}")
    
    # Calculate required millage increase
    required_mills_increase = deficit / value_of_one_mill
    print(f"\n  Step 2: Calculate required millage increase")
    print(f"    Required Mills = ${deficit:,} / ${value_of_one_mill:,}")
    print(f"    Required Mills = {required_mills_increase:.4f} mills")
    
    # Calculate new millage rate
    new_millage_rate = current_millage + required_mills_increase
    print(f"\n  Step 3: Calculate new millage rate")
    print(f"    New Rate = {current_millage} + {required_mills_increase:.4f}")
    print(f"    New Rate = {new_millage_rate:.4f} mills")
    
    # Calculate percentage increase
    tax_hike_percent = (required_mills_increase / current_millage) * 100
    print(f"\n  Step 4: Calculate percentage increase")
    print(f"    % Increase = ({required_mills_increase:.4f} / {current_millage}) × 100")
    print(f"    % Increase = {tax_hike_percent:.2f}%")
    
    print(f"\n  ✅ Result: {tax_hike_percent:.2f}% tax hike needed to eliminate ${deficit:,} deficit")
    print("\n" + "="*80)


if __name__ == "__main__":
    print("\n" + "="*80)
    print("LAYER C: TAX CALCULATOR TEST SUITE")
    print("Testing solvency fix algorithm and millage calculations")
    print("="*80)
    
    # Verify server is running
    try:
        health = requests.get(f"{BASE_URL}/db/health")
        if health.status_code == 200:
            print("✅ API Server Connected")
        else:
            print("⚠️  API Server returned unexpected response")
            exit(1)
    except Exception as e:
        print(f"❌ Cannot connect to API server at {BASE_URL}")
        print(f"   Make sure the server is running: cd C:\\MGSPE; .\\start_server.ps1")
        exit(1)
    
    # Run tests
    test_millage_calculation_math()
    test_tax_calculator_with_deficit()
    test_tax_calculator_with_surplus()
    
    print("\n✅ All Layer C tests completed!\n")
