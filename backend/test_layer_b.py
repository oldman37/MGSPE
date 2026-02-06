"""
Test script for Layer B: Capital Trigger Logic
Tests the projection engine with population-based triggers.
"""
import sys
from decimal import Decimal
from uuid import UUID
from app.database import SessionLocal
from app.repositories import DistrictRepository, CapitalTriggerRepository
from app.models.projection import ProjectionRequest, ProjectionAssumptions
from app.services.projection_engine import ProjectionEngine


def test_layer_b_triggers():
    """Test capital trigger detection and cost application."""
    db = SessionLocal()
    
    try:
        print("=" * 80)
        print("Testing Layer B: Capital Trigger Logic")
        print("=" * 80)
        
        # Get Sample County from database
        district_repo = DistrictRepository(db)
        districts = district_repo.get_all()
        
        if not districts:
            print("❌ No districts found. Run seed_data.py first.")
            return
        
        district = districts[0]
        print(f"\n📍 Using district: {district.name}")
        print(f"   ID: {district.id}")
        
        # Get capital triggers
        trigger_repo = CapitalTriggerRepository(db)
        district_uuid = UUID(district.id) if isinstance(district.id, str) else district.id
        db_triggers = trigger_repo.get_by_district(district_uuid)  # Get all triggers
        
        print(f"\n🚦 Loaded {len(db_triggers)} capital triggers:")
        for trigger in db_triggers:
            print(f"   • {trigger.name}")
            print(f"     Threshold: {trigger.trigger_population:,} population")
            print(f"     Capital: ${trigger.capital_cost:,.0f} | Operating: ${trigger.annual_operating_cost:,.0f}/year")
        
        # Convert triggers to engine format
        capital_triggers = []
        for trigger in db_triggers:
            capital_triggers.append({
                'id': trigger.id,
                'name': trigger.name,
                'description': trigger.description or trigger.name,
                'trigger_population': trigger.trigger_population,
                'capital_cost': float(trigger.capital_cost),
                'annual_operating_cost': float(trigger.annual_operating_cost)
            })
        
        # Create projection request with growth that will trigger events
        print("\n📊 Creating projection with aggressive growth to trigger events...")
        request = ProjectionRequest(
            district_id=1,  # Using integer ID as per Pydantic model
            start_year=2025,
            years_to_project=15,
            current_population=53500,  # Starting from 2025 population
            current_revenue=Decimal("36000000"),
            current_expenses=Decimal("35500000"),
            total_assessed_value=Decimal(str(district.total_assessed_property_value)),
            current_millage_rate=Decimal(str(district.current_millage_rate)),
            assumptions=ProjectionAssumptions(
                population_growth_rate=0.035,  # 3.5% growth - will cross thresholds
                revenue_growth_rate=0.025,     # 2.5% revenue growth
                expense_inflation_rate=0.030   # 3.0% expense growth
            )
        )
        
        print(f"   Start year: {request.start_year}")
        print(f"   Starting population: {request.current_population:,}")
        print(f"   Population growth: {request.assumptions.population_growth_rate*100:.1f}%")
        print(f"   Projection period: {request.years_to_project} years")
        
        # Run projection with Layer B enabled
        print("\n⚙️  Running projection engine with Layer B capital triggers...")
        engine = ProjectionEngine(request, capital_triggers=capital_triggers)
        result = engine.calculate_projection()
        
        # Display results
        print("\n" + "=" * 80)
        print("PROJECTION RESULTS")
        print("=" * 80)
        
        print(f"\n📈 Summary:")
        print(f"   Fiscal cliff year: {result.fiscal_cliff_year or 'None (surplus maintained)'}")
        print(f"   Triggers fired: {result.summary.get('triggers_fired', 0)}")
        print(f"   Total capital costs: ${result.summary.get('total_capital_costs', 0):,.2f}")
        print(f"   Annual operating costs: ${result.summary.get('total_annual_operating_costs', 0):,.2f}/year")
        
        # Show year-by-year results
        print(f"\n📅 Year-by-Year Projections:")
        print(f"{'Year':<6} {'Population':<12} {'Revenue':<15} {'Expenses':<15} {'Net Position':<15} {'Triggers':<50}")
        print("-" * 115)
        
        for proj in result.projections:
            pop_str = f"{proj.population:,}"
            rev_str = f"${proj.revenue:,.0f}"
            exp_str = f"${proj.expenses:,.0f}"
            net_str = f"${proj.net_position:,.0f}"
            status = "✓" if proj.net_position >= 0 else "✗"
            
            # Get trigger events for this year
            events_str = ""
            if proj.triggered_events:
                events_str = f"🔔 {len(proj.triggered_events)} fired"
            
            print(f"{proj.year:<6} {pop_str:<12} {rev_str:<15} {exp_str:<15} {net_str:<15} {events_str:<50}")
        
        # Show detailed trigger events
        if engine.fired_triggers:
            print(f"\n🔔 Triggered Capital Events:")
            for trigger in engine.fired_triggers:
                print(f"   Year {trigger['year']}: {trigger['name']}")
                print(f"      Population threshold: {trigger['population_threshold']:,}")
                print(f"      Capital cost: ${trigger['capital_cost']:,.0f}")
                print(f"      Annual operating cost: ${trigger['annual_operating_cost']:,.0f}")
        
        # Analysis
        print(f"\n💡 Analysis:")
        years_with_deficit = sum(1 for p in result.projections if p.net_position < 0)
        years_with_surplus = sum(1 for p in result.projections if p.net_position >= 0)
        
        print(f"   Years with surplus: {years_with_surplus}")
        print(f"   Years with deficit: {years_with_deficit}")
        
        if result.fiscal_cliff_year:
            print(f"   ⚠️  Budget becomes unsustainable in {result.fiscal_cliff_year}")
            print(f"   ⚠️  Time to insolvency: {result.fiscal_cliff_year - request.start_year} years")
        else:
            print(f"   ✓ Budget remains sustainable throughout projection period")
        
        # Compare with/without triggers
        print(f"\n🔬 Layer B Impact Analysis:")
        print(f"   Without capital triggers:")
        engine_no_triggers = ProjectionEngine(request, capital_triggers=[])
        result_no_triggers = engine_no_triggers.calculate_projection()
        
        cliff_with = result.fiscal_cliff_year or "None"
        cliff_without = result_no_triggers.fiscal_cliff_year or "None"
        
        print(f"      Fiscal cliff: {cliff_without}")
        print(f"   With capital triggers (Layer B):")
        print(f"      Fiscal cliff: {cliff_with}")
        print(f"      Triggers fired: {len(engine.fired_triggers)}")
        
        if result.fiscal_cliff_year and result_no_triggers.fiscal_cliff_year:
            impact_years = result.fiscal_cliff_year - result_no_triggers.fiscal_cliff_year
            if impact_years != 0:
                print(f"   📊 Triggers moved fiscal cliff by {abs(impact_years)} years {'earlier' if impact_years > 0 else 'later'}")
        
        print("\n" + "=" * 80)
        print("✅ Layer B capital trigger test completed successfully!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    test_layer_b_triggers()
