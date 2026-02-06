"""Unit tests for projection engine with database integration."""

import pytest
from decimal import Decimal
from app.services.projection_engine import ProjectionEngine
from app.models.projection import ProjectionRequest, ProjectionAssumptions


class TestProjectionEngine:
    """Tests for ProjectionEngine core functionality."""
    
    def test_basic_projection_layer_a(self):
        """Test basic projection without capital triggers (Layer A only)."""
        request = ProjectionRequest(
            district_id=1,
            start_year=2020,
            years_to_project=5,
            current_population=50000,
            current_revenue=Decimal("75000000"),
            current_expenses=Decimal("70000000"),
            total_assessed_value=Decimal("1500000000"),
            current_millage_rate=Decimal("18.5"),
            assumptions=ProjectionAssumptions(
                population_growth_rate=0.02,
                revenue_growth_rate=0.02,
                expense_inflation_rate=0.03
            )
        )
        
        engine = ProjectionEngine(request)
        result = engine.calculate_projection()
        
        assert result.district_id == 1
        assert len(result.projections) == 5
        
        # Verify year progression
        years = [y.year for y in result.projections]
        assert years == [2021, 2022, 2023, 2024, 2025]
        
        # Verify population growth
        first_year = result.projections[0]
        assert first_year.population > 50000  # Should be ~51000 (2% growth)
        
        last_year = result.projections[-1]
        assert last_year.population > first_year.population
        
        # Verify revenue growth
        assert first_year.revenue > 75000000
        assert last_year.revenue > first_year.revenue
        
        # Verify expense growth (should grow faster at 3%)
        assert first_year.expenses > 70000000
        assert last_year.expenses > first_year.expenses
    
    @pytest.mark.skip(reason="Capital triggers not yet implemented in current ProjectionEngine")
    def test_projection_with_capital_triggers(self):
        """Test projection with Layer B capital triggers."""
        pass
    
    @pytest.mark.skip(reason="Fiscal cliff detection not yet implemented in current ProjectionEngine")
    def test_fiscal_cliff_detection(self):
        """Test fiscal cliff detection when expenses exceed revenue."""
        pass
    
    @pytest.mark.skip(reason="Capital triggers not yet implemented in current ProjectionEngine")
    def test_no_triggers_when_threshold_not_met(self):
        """Test that triggers don't fire when population threshold not reached."""
        pass
    
    def test_compound_growth_calculation(self):
        """Test that compound growth is calculated correctly."""
        request = ProjectionRequest(
            district_id=1,
            start_year=2020,
            years_to_project=3,
            current_population=100000,
            current_revenue=Decimal("100000000"),
            current_expenses=Decimal("95000000"),
            total_assessed_value=Decimal("2000000000"),
            current_millage_rate=Decimal("18.5"),
            assumptions=ProjectionAssumptions(
                population_growth_rate=0.02,  # 2% growth
                revenue_growth_rate=0.03,  # 3% growth
                expense_inflation_rate=0.025  # 2.5% growth
            )
        )
        
        engine = ProjectionEngine()
        result = engine.project(request)
        
        # Year 1: Population should be 102,000 (100,000 * 1.02)
        year1 = result.projections[0]
        assert abs(year1.population - 102000) < 10
        
        # Year 2: Population should be 104,040 (102,000 * 1.02)
        year2 = result.projections[1]
        assert abs(year2.population - 104040) < 10
        
        # Year 3: Population should be 106,121 (104,040 * 1.02)
        year3 = result.projections[2]
        assert abs(year3.population - 106121) < 10
        
        # Year 1: Revenue should be 103,000,000 (100,000,000 * 1.03)
        assert abs(year1.revenue - 103000000) < 10000
        
        # Year 3: Revenue should be ~109,272,700 (100M * 1.03^3)
        expected_year3_revenue = 100000000 * (1.03 ** 3)
        assert abs(year3.revenue - expected_year3_revenue) < 10000

