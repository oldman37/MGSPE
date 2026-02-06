"""
Database Seed Script
Populates the database with sample data for testing Phase 2.
"""
from decimal import Decimal
from app.database import get_db_context
from app.models.database import District, FiscalYear, CapitalTrigger, Scenario

def seed_database():
    """Seed database with sample county data."""
    
    with get_db_context() as db:
        print("🌱 Seeding database with sample data...")
        
        # Check if data already exists
        existing_district = db.query(District).filter(District.name == "Sample County").first()
        if existing_district:
            print("⚠️  Sample data already exists. Skipping seed.")
            return
        
        # Create Sample District
        district = District(
            name="Sample County",
            state="MI",
            total_assessed_property_value=Decimal("1500000000"),  # $1.5B
            current_millage_rate=Decimal("28.5000"),
            bond_rating="AA+"
        )
        db.add(district)
        db.flush()  # Get the ID
        print(f"✓ Created district: {district.name} (ID: {district.id})")
        
        # Create Historical Fiscal Years (2020-2025)
        historical_years = [
            {"year": 2020, "population": 48000, "revenue": 30000000, "expenses": 28500000},
            {"year": 2021, "population": 49200, "revenue": 31200000, "expenses": 29800000},
            {"year": 2022, "population": 50100, "revenue": 32100000, "expenses": 31000000},
            {"year": 2023, "population": 51000, "revenue": 33000000, "expenses": 32200000},
            {"year": 2024, "population": 52200, "revenue": 34500000, "expenses": 33800000},
            {"year": 2025, "population": 53500, "revenue": 36000000, "expenses": 35500000},
        ]
        
        for year_data in historical_years:
            fiscal_year = FiscalYear(
                district_id=district.id,
                year=year_data["year"],
                population_count=year_data["population"],
                total_revenue=Decimal(str(year_data["revenue"])),
                total_expenses=Decimal(str(year_data["expenses"])),
                property_tax_revenue=Decimal(str(year_data["revenue"] * 0.65)),
                sales_tax_revenue=Decimal(str(year_data["revenue"] * 0.25)),
                other_revenue=Decimal(str(year_data["revenue"] * 0.10)),
                is_actual=True
            )
            db.add(fiscal_year)
        print(f"✓ Created {len(historical_years)} historical fiscal years")
        
        # Create Capital Triggers
        triggers = [
            {
                "name": "New Fire Station - East District",
                "description": "Required when population exceeds 55,000 to maintain 5-minute response times",
                "trigger_population": 55000,
                "capital_cost": 8500000,
                "annual_operating_cost": 1200000,
                "priority": 1
            },
            {
                "name": "Elementary School Expansion",
                "description": "Add 400 student capacity to existing school",
                "trigger_population": 58000,
                "capital_cost": 12000000,
                "annual_operating_cost": 800000,
                "priority": 2
            },
            {
                "name": "Wastewater Treatment Plant Upgrade",
                "description": "Expand capacity from 8MGD to 12MGD",
                "trigger_population": 60000,
                "capital_cost": 18000000,
                "annual_operating_cost": 600000,
                "priority": 1
            },
            {
                "name": "New Police Precinct",
                "description": "West side substation with 15 officers",
                "trigger_population": 65000,
                "capital_cost": 6500000,
                "annual_operating_cost": 1500000,
                "priority": 1
            },
            {
                "name": "High School Construction",
                "description": "New 1,200 student high school campus",
                "trigger_population": 70000,
                "capital_cost": 45000000,
                "annual_operating_cost": 3500000,
                "priority": 2
            }
        ]
        
        for trigger_data in triggers:
            trigger = CapitalTrigger(
                district_id=district.id,
                name=trigger_data["name"],
                description=trigger_data["description"],
                trigger_population=trigger_data["trigger_population"],
                capital_cost=Decimal(str(trigger_data["capital_cost"])),
                annual_operating_cost=Decimal(str(trigger_data["annual_operating_cost"])),
                priority=trigger_data["priority"],
                is_triggered=False
            )
            db.add(trigger)
        print(f"✓ Created {len(triggers)} capital triggers")
        
        # Create Sample Scenarios
        scenarios = [
            {
                "name": "Conservative Growth",
                "description": "Low growth projections with current tax rates",
                "user_id": "system",
                "pop_growth": 0.015,
                "inflation": 0.025,
                "revenue_growth": 0.012
            },
            {
                "name": "Moderate Growth",
                "description": "Expected growth with slight revenue increases",
                "user_id": "system",
                "pop_growth": 0.025,
                "inflation": 0.030,
                "revenue_growth": 0.020
            },
            {
                "name": "Aggressive Growth",
                "description": "High growth scenario with development",
                "user_id": "system",
                "pop_growth": 0.040,
                "inflation": 0.035,
                "revenue_growth": 0.028
            }
        ]
        
        for scenario_data in scenarios:
            scenario = Scenario(
                district_id=district.id,
                user_id=scenario_data["user_id"],
                name=scenario_data["name"],
                description=scenario_data["description"],
                assumed_pop_growth_rate=Decimal(str(scenario_data["pop_growth"])),
                assumed_inflation_rate=Decimal(str(scenario_data["inflation"])),
                assumed_revenue_growth_rate=Decimal(str(scenario_data["revenue_growth"])),
                start_year=2026,
                years_to_project=20
            )
            db.add(scenario)
        print(f"✓ Created {len(scenarios)} sample scenarios")
        
        db.commit()
        print("✅ Database seeded successfully!")


if __name__ == "__main__":
    print("=" * 60)
    print("MGSPE Database Seed Script")
    print("=" * 60)
    seed_database()
