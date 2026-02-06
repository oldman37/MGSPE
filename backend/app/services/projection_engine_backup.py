"""
Projection Engine Service - Layer A & B: Linear Projection with Capital Triggers

Implements the mathematical models for fiscal projections:
- Layer A: Revenue growth through compound interest
- Layer A: Expense inflation calculations
- Layer A: Net position tracking
- Layer B: Population-based capital trigger detection
- Layer B: Step-function cost additions when triggers fire
"""
import logging
from decimal import Decimal
from typing import List, Optional, Dict, Any
from app.models.projection import (
    ProjectionRequest,
    YearlyProjection,
    SolvencyAlert,
    ProjectionResponse
)

logger = logging.getLogger(__name__)


class ProjectionEngine:
    """
    Core mathematical engine for fiscal projections.
    
    Layer A: Implements linear compounding growth models for
    revenue and expenses based on user-defined assumptions.
    
    Layer B: Detects population thresholds and fires capital
    investment triggers with associated cost impacts.
    """
    
    def __init__(self, request: ProjectionRequest, capital_triggers: Optional[List[Dict[str, Any]]] = None):
        """
        Initialize projection engine with request parameters.
        
        Args:
            request: Projection request with base assumptions
            capital_triggers: Optional list of capital trigger dictionaries with fields:
                - id: Trigger UUID
                - trigger_population: Population threshold
                - capital_cost: One-time capital expense
                - annual_operating_cost: Recurring annual expense
                - name: Trigger name for reporting
                - description: Trigger description
        """
        self.request = request
        self.assumptions = request.assumptions
        self.capital_triggers = capital_triggers or []
        self.fired_triggers: List[Dict[str, Any]] = []  # Track which triggers have fired
        
    def calculate_projection(self) -> ProjectionResponse:
        """
        Execute the full projection calculation.
        
        Returns:
            ProjectionResponse with yearly projections and summary data
        """
        logger.info(f"Starting projection for district {self.request.district_id}, "
                   f"{self.request.years_to_project} years")
        
        projections = []
        fiscal_cliff_year = None
        
        # Starting values
        current_pop = self.request.current_population
        current_rev = self.request.current_revenue
        current_exp = self.request.current_expenses
        
        for year_offset in range(1, self.request.years_to_project + 1):
            year = self.request.start_year + year_offset
            
            # Layer A: Linear Projection using compound growth
            projected_population = self._project_population(current_pop, year_offset)
            projected_revenue = self._project_revenue(current_rev, year_offset)
            projected_expenses = self._project_expenses(current_exp, year_offset)
            
            # Layer B: Check for capital trigger events based on population
            triggered_events = self._check_triggers(projected_population, year)
            
            # Layer B: Apply trigger costs to expenses
            capital_costs, operating_costs = self._calculate_trigger_costs(year)
            total_trigger_costs = capital_costs + operating_costs
            
            if total_trigger_costs > 0:
                logger.info(f"Year {year}: Adding ${total_trigger_costs:,.2f} in trigger costs "
                          f"(Capital: ${capital_costs:,.2f}, Operating: ${operating_costs:,.2f})")
            
            # Adjust expenses with trigger costs
            projected_expenses = projected_expenses + total_trigger_costs
            
            # Calculate net position
            net_position = projected_revenue - projected_expenses
            
            # Determine solvency status
            solvency_alert = self._calculate_solvency_alert(
                net_position,
                projected_revenue,
                projected_expenses
            )
            
            # Track first deficit year
            if fiscal_cliff_year is None and net_position < 0:
                fiscal_cliff_year = year
                logger.warning(f"Fiscal cliff detected in year {year}")
            
            # Create yearly projection
            yearly_projection = YearlyProjection(
                year=year,
                population=projected_population,
                revenue=float(projected_revenue),
                expenses=float(projected_expenses),
                net_position=float(net_position),
                solvency_alert=solvency_alert,
                triggered_events=triggered_events
            )
            
            projections.append(yearly_projection)
        
        # Generate summary statistics
        summary = self._generate_summary(projections, fiscal_cliff_year)
        
        return ProjectionResponse(
            district_id=self.request.district_id,
            start_year=self.request.start_year,
            projections=projections,
            fiscal_cliff_year=fiscal_cliff_year,
            summary=summary
        )
    
    def _project_population(self, current_population: int, years: int) -> int:
        """
        Project population using compound growth.
        
        Formula: Population(t) = Population(0) × (1 + growth_rate)^t
        """
        growth_rate = self.assumptions.population_growth_rate
        projected = current_population * ((1 + growth_rate) ** years)
        return int(projected)
    
    def _project_revenue(self, current_revenue: Decimal, years: int) -> Decimal:
        """
        Project revenue using compound growth.
        
        Formula: Revenue(t) = Revenue(0) × (1 + growth_rate)^t
        """
        growth_rate = Decimal(str(self.assumptions.revenue_growth_rate))
        base = Decimal("1") + growth_rate
        projected = current_revenue * (base ** years)
        return projected.quantize(Decimal("0.01"))
    
    def _project_expenses(self, current_expenses: Decimal, years: int) -> Decimal:
        """
        Project expenses using compound inflation.
        
        Formula: Expenses(t) = Expenses(0) × (1 + inflation_rate)^t
        """
        inflation_rate = Decimal(str(self.assumptions.expense_inflation_rate))
        base = Decimal("1") + inflation_rate
        projected = current_expenses * (base ** years)
        return projected.quantize(Decimal("0.01"))
    
    def _calculate_solvency_alert(
        self,
        net_position: Decimal,
        revenue: Decimal,
        expenses: Decimal,
        year: int,
        all_projections: Optional[List[YearlyProjection]] = None
    ) -> SolvencyAlert:
        """
        Layer C: Enhanced solvency calculator with multi-tier alerts and tax impact.
        
        Provides:
        - Graduated severity levels (SURPLUS, AT_RISK, DEFICIT, CRITICAL)
        - Precise millage rate calculations
        - Resident tax impact estimates
        - Multi-year cumulative analysis (if all_projections provided)
        
        Args:
            net_position: Revenue - expenses for this year
            revenue: Total revenue for this year
            expenses: Total expenses for this year
            year: Current projection year
            all_projections: Optional list of all year projections for cumulative analysis
            
        Returns:
            Enhanced SolvencyAlert with detailed tax recommendations
        """
        # Edge case validation
        if self.request.total_assessed_value <= 0:
            logger.error("Invalid total_assessed_value: must be positive")
            raise ValueError("total_assessed_value must be positive for tax calculations")
        
        if revenue <= 0:
            logger.error("Invalid revenue: must be positive")
            raise ValueError("revenue must be positive for solvency calculations")
        
        # Determine solvency status and severity level
        status, severity_level = self._determine_severity_level(net_position, revenue)
        
        # Handle surplus case
        if net_position >= 0:
            logger.info(f\"Year {year}: Solvency status {status}, surplus ${float(net_position):,.2f}\")\n            return SolvencyAlert(\n                status=status,\n                severity_level=severity_level,\n                deficit_amount=None,\n                deficit_percentage=None,\n                required_additional_mills=None,\n                required_new_millage_rate=None,\n                required_tax_hike_percent=None,\n                tax_impact=None,\n                alert_message=f\"Budget surplus of ${float(net_position):,.0f}. Consider reserve fund allocation.\",\n                recommendation=\"Allocate surplus to capital reserve fund or emergency reserves to prepare for future needs.\",\n                cumulative_deficit=None,\n                deficit_years_count=None\n            )\n        \n        # Deficit detected - calculate metrics\n        deficit = abs(net_position)\n        deficit_percentage = float((net_position / revenue) * Decimal(\"100\"))\n        \n        # Calculate required millage increase\n        value_of_one_mill = self._calculate_value_of_one_mill()\n        required_mills_increase = self._calculate_required_millage_increase(deficit, value_of_one_mill)\n        required_new_millage = self.request.current_millage_rate + required_mills_increase\n        \n        # Calculate percentage increase (handle zero current millage)\n        if self.request.current_millage_rate > 0:\n            tax_hike_percent = float(\n                (required_mills_increase / self.request.current_millage_rate) * Decimal(\"100\")\n            )\n        else:\n            logger.warning(\"current_millage_rate is zero, cannot calculate percentage increase\")\n            tax_hike_percent = None\n        \n        # Calculate tax impact on residents\n        tax_impact = self._calculate_tax_impact_per_household(required_mills_increase)\n        \n        # Generate alert message and recommendation based on severity\n        alert_message, recommendation = self._generate_alert_text(\n            status, deficit, deficit_percentage, required_mills_increase\n        )\n        \n        # Cumulative analysis (if this is the final year)\n        cumulative_deficit_total = None\n        deficit_years_count = None\n        if all_projections:\n            cumulative_metrics = self._analyze_cumulative_deficit(all_projections)\n            cumulative_deficit_total = cumulative_metrics.get('total_deficit')\n            deficit_years_count = cumulative_metrics.get('deficit_years')\n            logger.info(f\"Cumulative deficit analysis: {deficit_years_count} deficit years, \"\n                       f\"${cumulative_deficit_total:,.0f} total\")\n        \n        logger.info(f\"Year {year}: Solvency status {status}, deficit {deficit_percentage:.2f}%, \"\n                   f\"required mills: {float(required_mills_increase):.2f}\")\n        logger.info(f\"Tax impact: +${tax_impact['annual_increase']:,.2f}/year per $200k home\")\n        \n        return SolvencyAlert(\n            status=status,\n            severity_level=severity_level,\n            deficit_amount=float(deficit),\n            deficit_percentage=round(deficit_percentage, 2),\n            required_additional_mills=float(required_mills_increase.quantize(Decimal(\"0.01\"))),\n            required_new_millage_rate=float(required_new_millage.quantize(Decimal(\"0.01\"))),\n            required_tax_hike_percent=round(tax_hike_percent, 2) if tax_hike_percent else None,\n            tax_impact=tax_impact,\n            alert_message=alert_message,\n            recommendation=recommendation,\n            cumulative_deficit=cumulative_deficit_total,\n            deficit_years_count=deficit_years_count\n        )
    
    def _check_triggers(self, projected_population: int, year: int) -> List[str]:
        """
        Layer B: Check if any capital triggers should fire based on population.
        
        Step-function logic: When projected population crosses a threshold,
        the trigger fires and is marked with the year it occurred.
        
        Args:
            projected_population: Population for this projection year
            year: Current projection year
            
        Returns:
            List of trigger descriptions that fired this year
        """
        triggered_events = []
        
        for trigger in self.capital_triggers:
            # Check if trigger threshold is met and hasn't fired yet
            trigger_pop = trigger.get('trigger_population', 0)
            already_fired = any(t['id'] == trigger['id'] for t in self.fired_triggers)
            
            if projected_population >= trigger_pop and not already_fired:
                # Fire the trigger
                trigger_data = {
                    'id': trigger['id'],
                    'name': trigger['name'],
                    'year': year,
                    'capital_cost': trigger['capital_cost'],
                    'annual_operating_cost': trigger['annual_operating_cost'],
                    'population_threshold': trigger_pop
                }
                self.fired_triggers.append(trigger_data)
                
                event_description = (f"{trigger['name']} (Population: {projected_population:,} "
                                   f">= {trigger_pop:,})")
                triggered_events.append(event_description)
                
                logger.info(f"Year {year}: Trigger fired - {trigger['name']} at population {projected_population:,}")
        
        return triggered_events
    
    def _calculate_trigger_costs(self, year: int) -> tuple[Decimal, Decimal]:
        """
        Layer B: Calculate capital and operating costs from fired triggers.
        
        Capital costs apply only in the year the trigger fires.
        Operating costs apply in the year fired and all subsequent years.
        
        Args:
            year: Current projection year
            
        Returns:
            Tuple of (capital_costs, operating_costs) for this year
        """
        capital_costs = Decimal("0")
        operating_costs = Decimal("0")
        
        for trigger in self.fired_triggers:
            # Capital cost applies only in the year trigger fires
            if trigger['year'] == year:
                capital_costs += Decimal(str(trigger['capital_cost']))
            
            # Operating costs apply from trigger year onward
            if trigger['year'] <= year:
                operating_costs += Decimal(str(trigger['annual_operating_cost']))
        
        return capital_costs, operating_costs
    
    def _generate_summary(
        self,
        projections: List[YearlyProjection],
        fiscal_cliff_year: Optional[int]
    ) -> dict:
        """Generate summary statistics for the projection period."""
        total_deficit = sum(
            abs(p.net_position) for p in projections if p.net_position < 0
        )
        
        total_surplus = sum(
            p.net_position for p in projections if p.net_position >= 0
        )
        
        years_until_insolvency = None
        if fiscal_cliff_year:
            years_until_insolvency = fiscal_cliff_year - self.request.start_year
        
        # Calculate total trigger costs
        total_capital_costs = sum(Decimal(str(t['capital_cost'])) for t in self.fired_triggers)
        total_ongoing_operating_costs = sum(Decimal(str(t['annual_operating_cost'])) for t in self.fired_triggers)
        
        return {
            "years_until_insolvency": years_until_insolvency,
            "total_projected_deficit": float(total_deficit),
            "total_projected_surplus": float(total_surplus),
            "final_year_net_position": float(projections[-1].net_position) if projections else 0,
            "avg_annual_revenue_growth": self.assumptions.revenue_growth_rate * 100,
            "avg_annual_expense_growth": self.assumptions.expense_inflation_rate * 100,
            "triggers_fired": len(self.fired_triggers),
            "total_capital_costs": float(total_capital_costs),
            "total_annual_operating_costs": float(total_ongoing_operating_costs)
        }
