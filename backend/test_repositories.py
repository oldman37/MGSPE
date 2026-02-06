"""
Test script to verify repository layer functionality.
"""
from app.database import SessionLocal
from app.repositories import (
    DistrictRepository,
    FiscalYearRepository,
    CapitalTriggerRepository,
    ScenarioRepository,
    AuditLogRepository
)


def test_repositories():
    """Test all repository operations."""
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("Testing Repository Layer")
        print("=" * 60)
        
        # Test District Repository
        print("\n📋 District Repository")
        print("-" * 60)
        district_repo = DistrictRepository(db)
        
        districts = district_repo.get_all()
        print(f"Total districts: {len(districts)}")
        
        if districts:
            district = districts[0]
            print(f"Sample district: {district.name}")
            print(f"  ID: {district.id}")
            print(f"  Assessed Value: ${district.total_assessed_property_value:,.0f}")
            print(f"  Millage Rate: {district.current_millage_rate}")
            print(f"  Bond Rating: {district.bond_rating}")
        
        # Test FiscalYear Repository
        print("\n📊 FiscalYear Repository")
        print("-" * 60)
        fiscal_repo = FiscalYearRepository(db)
        
        if districts:
            historical = fiscal_repo.get_by_district(
                district.id, 
                historical_only=True
            )
            print(f"Historical years: {len(historical)}")
            
            if historical:
                latest = fiscal_repo.get_latest_historical(district.id)
                print(f"Latest historical year: {latest.year}")
                print(f"  Population: {latest.population_count:,}")
                print(f"  Revenue: ${latest.total_revenue:,.2f}")
                print(f"  Expenses: ${latest.total_expenses:,.2f}")
                surplus = float(latest.total_revenue) - float(latest.total_expenses)
                print(f"  Surplus/Deficit: ${surplus:,.2f}")
        
        # Test CapitalTrigger Repository
        print("\n🚦 CapitalTrigger Repository")
        print("-" * 60)
        trigger_repo = CapitalTriggerRepository(db)
        
        if districts:
            triggers = trigger_repo.get_by_district(
                district.id,
                pending_only=True
            )
            print(f"Pending triggers: {len(triggers)}")
            
            if triggers:
                print("\nTrigger details:")
                for t in triggers[:3]:  # Show first 3
                    print(f"  • {t.description}")
                    print(f"    Threshold: {t.trigger_population:,} population")
                    print(f"    Capital cost: ${t.capital_cost:,.0f}")
                    print(f"    Operating cost: ${t.annual_operating_cost:,.0f}/year")
            
            # Test population-based query
            if historical:
                current_pop = latest.population_count
                should_fire = trigger_repo.get_pending_below_population(
                    district.id,
                    current_pop
                )
                print(f"\nTriggers that should have fired at pop {current_pop:,}: {len(should_fire)}")
        
        # Test Scenario Repository
        print("\n🎯 Scenario Repository")
        print("-" * 60)
        scenario_repo = ScenarioRepository(db)
        
        if districts:
            scenarios = scenario_repo.get_by_district(district.id)
            print(f"Total scenarios: {len(scenarios)}")
            
            if scenarios:
                print("\nScenario details:")
                for s in scenarios:
                    print(f"  • {s.name}")
                    print(f"    Pop growth: {float(s.assumed_pop_growth_rate)*100:.1f}% | Revenue growth: {float(s.assumed_revenue_growth_rate)*100:.1f}%")
                    print(f"    Start: {s.start_year} | Years: {s.years_to_project}")
        
        # Test AuditLog Repository
        print("\n📝 AuditLog Repository")
        print("-" * 60)
        audit_repo = AuditLogRepository(db)
        
        # Create a test audit log
        test_log = audit_repo.log_action(
            user_id="test@example.com",
            action="TEST_READ",
            table_name="districts",
            record_id=district.id if districts else None
        )
        print(f"Created test audit log: {test_log.id}")
        
        # Query audit logs
        recent = audit_repo.get_recent(hours=24, limit=10)
        print(f"Audit logs in last 24 hours: {len(recent)}")
        
        if recent:
            print("\nRecent audit entries:")
            for log in recent[:5]:  # Show first 5
                print(f"  • {log.action} on {log.table_name} by {log.user_id}")
                print(f"    Time: {log.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        
        print("\n" + "=" * 60)
        print("✅ All repository tests completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    test_repositories()
