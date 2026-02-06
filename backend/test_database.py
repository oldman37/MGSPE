"""
Database Query Test Script
Verifies data and demonstrates ORM queries.
"""
from app.database import get_db_context
from app.models.database import District, FiscalYear, CapitalTrigger, Scenario

def test_queries():
    """Run test queries to verify database."""
    
    with get_db_context() as db:
        print("=" * 70)
        print("DATABASE VERIFICATION QUERIES")
        print("=" * 70)
        
        # Query Districts
        print("\n📊 DISTRICTS:")
        districts = db.query(District).all()
        for district in districts:
            print(f"  • {district.name}")
            print(f"    - Assessed Value: ${district.total_assessed_property_value:,.2f}")
            print(f"    - Millage Rate: {district.current_millage_rate} mills")
            print(f"    - Bond Rating: {district.bond_rating}")
            print(f"    - District ID: {district.id}")
        
        # Query Fiscal Years
        print(f"\n📅 FISCAL YEARS (Historical Data):")
        fiscal_years = db.query(FiscalYear).filter(
            FiscalYear.is_actual == True
        ).order_by(FiscalYear.year).all()
        
        print(f"  {'Year':<8} {'Population':<12} {'Revenue':<15} {'Expenses':<15} {'Surplus/Deficit':<15}")
        print("  " + "-" * 75)
        for fy in fiscal_years:
            surplus = fy.total_revenue - fy.total_expenses
            status = "+" if surplus >= 0 else ""
            print(f"  {fy.year:<8} {fy.population_count:<12,} "
                  f"${fy.total_revenue:<14,.0f} ${fy.total_expenses:<14,.0f} "
                  f"{status}${surplus:,.0f}")
        
        # Query Capital Triggers
        print(f"\n🏗️  CAPITAL TRIGGERS (Infrastructure Requirements):")
        triggers = db.query(CapitalTrigger).order_by(
            CapitalTrigger.trigger_population
        ).all()
        
        for trigger in triggers:
            status = "🔴 TRIGGERED" if trigger.is_triggered else "⚪ Pending"
            print(f"\n  {status} - {trigger.name}")
            print(f"    Population Threshold: {trigger.trigger_population:,}")
            print(f"    Capital Cost: ${trigger.capital_cost:,.0f}")
            print(f"    Annual Operating Cost: ${trigger.annual_operating_cost:,.0f}")
            if trigger.description:
                print(f"    Description: {trigger.description}")
        
        # Query Scenarios
        print(f"\n🎯 PROJECTION SCENARIOS:")
        scenarios = db.query(Scenario).all()
        
        for scenario in scenarios:
            print(f"\n  • {scenario.name}")
            print(f"    - Population Growth: {scenario.assumed_pop_growth_rate * 100:.2f}%")
            print(f"    - Inflation Rate: {scenario.assumed_inflation_rate * 100:.2f}%")
            print(f"    - Revenue Growth: {scenario.assumed_revenue_growth_rate * 100:.2f}%")
            print(f"    - Projection Period: {scenario.start_year} - {scenario.start_year + scenario.years_to_project}")
            if scenario.description:
                print(f"    - {scenario.description}")
        
        # Summary Statistics
        print("\n" + "=" * 70)
        print("📈 SUMMARY STATISTICS:")
        print(f"  Total Districts: {db.query(District).count()}")
        print(f"  Historical Years: {db.query(FiscalYear).filter(FiscalYear.is_actual == True).count()}")
        print(f"  Capital Triggers: {db.query(CapitalTrigger).count()}")
        print(f"  Untriggered Triggers: {db.query(CapitalTrigger).filter(CapitalTrigger.is_triggered == False).count()}")
        print(f"  Saved Scenarios: {db.query(Scenario).count()}")
        print("=" * 70)


if __name__ == "__main__":
    test_queries()
