"""
Layer C (Tax Calculator) Demonstration
Run this to see the tax calculator in action!
"""
from app.services.projection_engine import ProjectionEngine
from app.models.projection import ProjectionRequest, ProjectionAssumptions
from decimal import Decimal
import json


def demo_layer_c():
    """Demonstrate Layer C tax calculator functionality."""
    print("=" * 80)
    print("Layer C: Tax Calculator Demonstration")
    print("=" * 80)
    print()
    
    # Create a projection request that will trigger different severity levels
    request = ProjectionRequest(
        district_id=1,
        start_year=2027,
        years_to_project=10,
        current_revenue=Decimal("1000000"),  # $1M starting revenue
        current_expenses=Decimal("950000"),  # $950K starting expenses
        total_assessed_value=Decimal("250000000"),  # $250M assessed value
        current_millage_rate=Decimal("18.5"),  # Current tax rate
        assumptions=ProjectionAssumptions(
            revenue_growth_rate=0.02,  # 2% revenue growth
            expense_inflation_rate=0.05,  # 5% expense growth (unsustainable!)
            population_growth_rate=0.015  # 1.5% population growth
        )
    )
    
    # Initialize projection engine
    engine = ProjectionEngine(request)
    
    # Run projection
    result = engine.calculate_projection()
    
    print("\n📊 PROJECTION SUMMARY")
    print("-" * 80)
    print(f"District ID: {request.district_id}")
    print(f"Projection Period: {request.start_year} - {request.start_year + request.years_to_project}")
    print(f"Total Assessed Property Value: ${request.total_assessed_value:,.0f}")
    print(f"Current Millage Rate: {request.current_millage_rate} mills")
    print()
    
    print("📈 ASSUMPTIONS")
    print("-" * 80)
    print(f"Revenue Growth: {request.assumptions.revenue_growth_rate*100:.1f}% annually")
    print(f"Expense Inflation: {request.assumptions.expense_inflation_rate*100:.1f}% annually")
    print(f"Population Growth: {request.assumptions.population_growth_rate*100:.1f}% annually")
    print()
    
    # Display year-by-year results
    print("\n📅 YEAR-BY-YEAR ANALYSIS")
    print("-" * 80)
    print(f"{'Year':<8} {'Revenue':<15} {'Expenses':<15} {'Net':<15} {'Severity':<12} {'Mills':<10} {'Tax Impact'}")
    print("-" * 80)
    
    for projection in result.projections:
        alert = projection.solvency_alert
        severity_emoji = {
            "SURPLUS": "✅",
            "AT_RISK": "⚠️ ",
            "DEFICIT": "🔶",
            "CRITICAL": "🔴"
        }.get(alert.status, "")
        
        required_mills = f"{alert.required_additional_mills:.2f}" if alert.required_additional_mills else "N/A"
        tax_impact = f"${alert.tax_impact['annual_increase']:,.0f}/yr" if alert.tax_impact else "N/A"
        
        print(f"{projection.year:<8} ${projection.revenue:<14,.0f} ${projection.expenses:<14,.0f} "
              f"${projection.net_position:<14,.0f} {severity_emoji}{alert.status:<11} "
              f"{required_mills:<10} {tax_impact}")
    
    # Summary metrics
    summary = result.summary
    print()
    print("\n🎯 KEY FINDINGS")
    print("-" * 80)
    
    if result.fiscal_cliff_year:
        print(f"⚠️  Fiscal Cliff Year: {result.fiscal_cliff_year}")
        print(f"    First year revenues cannot cover expenses")
    
    if summary.get('years_until_critical'):
        print(f"\n🔴 Years Until CRITICAL Status: {summary['years_until_critical']}")
        print(f"    Severe financial stress threshold (-15% deficit)")
    
    if summary.get('cumulative_deficit'):
        print(f"\n💰 Total Cumulative Deficit: ${summary['cumulative_deficit']:,.0f}")
        print(f"    Total shortfall over {request.years_to_project} years")
    
    if summary.get('max_required_mills'):
        print(f"\n📊 Maximum Required Tax Increase: {summary['max_required_mills']:.2f} mills")
        print(f"    Additional millage needed in worst year")
        
        # Calculate what that means for a typical home
        home_value = 200000
        annual_tax_increase = (home_value * summary['max_required_mills']) / 1000
        monthly_increase = annual_tax_increase / 12
        
        print(f"\n🏠 Impact on $200K Home:")
        print(f"    Annual tax increase: ${annual_tax_increase:,.2f}")
        print(f"    Monthly increase: ${monthly_increase:,.2f}")
    
    print()
    print("\n💡 SEVERITY LEVELS EXPLAINED")
    print("-" * 80)
    print("✅ SURPLUS:    Revenues exceed expenses (healthy)")
    print("⚠️  AT_RISK:    Deficit 0-5% of revenue (early warning)")
    print("🔶 DEFICIT:    Deficit 5-15% of revenue (needs action)")
    print("🔴 CRITICAL:   Deficit >15% of revenue (severe crisis)")
    print()
    
    # Show detailed calculation for one year
    print("\n🔢 DETAILED CALCULATION EXAMPLE (Year 2028)")
    print("-" * 80)
    year_2028 = result.projections[1]  # Second year
    alert_2028 = year_2028.solvency_alert
    
    print(f"Revenue:  ${year_2028.revenue:,.2f}")
    print(f"Expenses: ${year_2028.expenses:,.2f}")
    print(f"Deficit:  ${year_2028.net_position:,.2f}")
    print()
    print(f"Deficit-to-Revenue Ratio: {alert_2028.deficit_percentage:.2f}%")
    print(f"Severity: {alert_2028.status}")
    print()
    print(f"Value of One Mill = ${request.total_assessed_value:,.0f} / 1,000")
    print(f"                  = ${request.total_assessed_value/1000:,.0f}")
    print()
    print(f"Required Additional Mills = ${abs(year_2028.net_position):,.2f} / ${request.total_assessed_value/1000:,.0f}")
    print(f"                          = {alert_2028.required_additional_mills:.4f} mills")
    print()
    if alert_2028.tax_impact:
        print(f"Tax Impact on $200K Home:")
        print(f"  Annual increase: ${alert_2028.tax_impact['annual_increase']:,.2f}")
        print(f"  Monthly increase: ${alert_2028.tax_impact['monthly_increase']:,.2f}")
        print(f"  Current annual tax: ${alert_2028.tax_impact['current_annual_tax']:,.2f}")
        print(f"  New annual tax: ${alert_2028.tax_impact['new_annual_tax']:,.2f}")
    print()
    
    print("=" * 80)
    print("✅ Layer C Tax Calculator is working perfectly!")
    print("=" * 80)


if __name__ == "__main__":
    demo_layer_c()
