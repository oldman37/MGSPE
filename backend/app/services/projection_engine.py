"""
Projection Engine Service - Layer A, B & C: Enhanced with Tax Calculator

Implements the mathematical models for fiscal projections:
- Layer A: Revenue growth through compound interest
- Layer A: Expense inflation calculations
- Layer A: Net position tracking
- Layer B: Population-based capital trigger detection
- Layer B: Step-function cost additions when triggers fire
- Layer C: Tax calculator with solvency alerts and millage recommendations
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
    
    Layer C: Calculates tax impacts and provides intelligent
    solvency alerts with millage rate recommendations.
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
            
            # Layer C: Determine solvency status (pass final year projections for cumulative analysis)
            is_final_year = (year_offset == self.request.years_to_project)
            solvency_alert = self._calculate_solvency_alert(
                net_position,
                projected_revenue,
                projected_expenses,
                year,
                all_projections=projections if is_final_year else None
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
            logger.info(f"Year {year}: Solvency status {status}, surplus ${float(net_position):,.2f}")
            return SolvencyAlert(
                status=status,
                severity_level=severity_level,
                deficit_amount=None,
                deficit_percentage=None,
                required_additional_mills=None,
                required_new_millage_rate=None,
                required_tax_hike_percent=None,
                tax_impact=None,
                alert_message=f"Budget surplus of ${float(net_position):,.0f}. Consider reserve fund allocation.",
                recommendation="Allocate surplus to capital reserve fund or emergency reserves to prepare for future needs.",
                cumulative_deficit=None,
                deficit_years_count=None
            )
        
        # Deficit detected - calculate metrics
        deficit = abs(net_position)
        deficit_percentage = float((net_position / revenue) * Decimal("100"))
        
        # Calculate required millage increase
        value_of_one_mill = self._calculate_value_of_one_mill()
        required_mills_increase = self._calculate_required_millage_increase(deficit, value_of_one_mill)
        required_new_millage = self.request.current_millage_rate + required_mills_increase
        
        # Calculate percentage increase (handle zero current millage)
        if self.request.current_millage_rate > 0:
            tax_hike_percent = float(
                (required_mills_increase / self.request.current_millage_rate) * Decimal("100")
            )
        else:
            logger.warning("current_millage_rate is zero, cannot calculate percentage increase")
            tax_hike_percent = None
        
        # Calculate tax impact on residents
        tax_impact = self._calculate_tax_impact_per_household(required_mills_increase)
        
        # Generate alert message and recommendation based on severity
        alert_message, recommendation = self._generate_alert_text(
            status, deficit, deficit_percentage, required_mills_increase
        )
        
        # Cumulative analysis (if this is the final year)
        cumulative_deficit_total = None
        deficit_years_count = None
        if all_projections:
            cumulative_metrics = self._analyze_cumulative_deficit(all_projections)
            cumulative_deficit_total = cumulative_metrics.get('total_deficit')
            deficit_years_count = cumulative_metrics.get('deficit_years')
            logger.info(f"Cumulative deficit analysis: {deficit_years_count} deficit years, "
                       f"${cumulative_deficit_total:,.0f} total")
        
        logger.info(f"Year {year}: Solvency status {status}, deficit {deficit_percentage:.2f}%, "
                   f"required mills: {float(required_mills_increase):.2f}")
        logger.info(f"Tax impact: +${tax_impact['annual_increase']:,.2f}/year per $200k home")
        
        return SolvencyAlert(
            status=status,
            severity_level=severity_level,
            deficit_amount=float(deficit),
            deficit_percentage=round(deficit_percentage, 2),
            required_additional_mills=float(required_mills_increase.quantize(Decimal("0.01"))),
            required_new_millage_rate=float(required_new_millage.quantize(Decimal("0.01"))),
            required_tax_hike_percent=round(tax_hike_percent, 2) if tax_hike_percent else None,
            tax_impact=tax_impact,
            alert_message=alert_message,
            recommendation=recommendation,
            cumulative_deficit=cumulative_deficit_total,
            deficit_years_count=deficit_years_count
        )
    
    def _calculate_value_of_one_mill(self) -> Decimal:
        """
        Calculate the value of one mill for this district.
        
        Formula: Value of 1 Mill = Total Assessed Property Value / 1,000
        
        Returns:
            Decimal: Revenue generated by 1 mill of taxation
        """
        value = self.request.total_assessed_value / Decimal("1000")
        
        # Warn if assessed value is suspiciously low
        if value < Decimal("1000"):
            logger.warning(f"Very low assessed value: {self.request.total_assessed_value}, "
                         f"value of 1 mill = ${float(value):,.2f}")
        
        return value
    
    def _calculate_required_millage_increase(
        self,
        deficit: Decimal,
        value_of_one_mill: Decimal
    ) -> Decimal:
        """
        Calculate the additional millage needed to cover a budget deficit.
        
        Formula: Required Additional Mills = Budget Deficit / Value of 1 Mill
        
        Args:
            deficit: Budget deficit amount (positive number)
            value_of_one_mill: Revenue generated by 1 mill
            
        Returns:
            Decimal: Additional mills needed
        """
        return deficit / value_of_one_mill
    
    def _determine_severity_level(
        self,
        net_position: Decimal,
        total_revenue: Decimal
    ) -> tuple[str, int]:
        """
        Determine solvency status based on deficit-to-revenue ratio.
        
        Thresholds (based on GFOA and Moody's standards):
        - SURPLUS: Net Position >= 0
        - AT_RISK: -5% <= (Deficit / Revenue) < 0%
        - DEFICIT: -15% <= (Deficit / Revenue) < -5%
        - CRITICAL: (Deficit / Revenue) < -15%
        
        Args:
            net_position: Revenue - expenses
            total_revenue: Total revenue for the year
            
        Returns:
            Tuple of (status_string, severity_int)
        """
        if net_position >= 0:
            return ("SURPLUS", 0)
        
        # Calculate deficit percentage
        deficit_percentage = (net_position / total_revenue) * Decimal("100")
        
        if deficit_percentage >= Decimal("-5"):
            return ("AT_RISK", 1)
        elif deficit_percentage >= Decimal("-15"):
            return ("DEFICIT", 2)
        else:
            return ("CRITICAL", 3)
    
    def _calculate_tax_impact_per_household(
        self,
        additional_mills: Decimal,
        median_home_value: Decimal = Decimal("200000")
    ) -> dict:
        """
        Calculate tax impact for typical homeowner.
        
        Formula: Additional Annual Tax = (Median Home Value × Additional Mills) / 1,000
        
        Args:
            additional_mills: Additional millage rate needed
            median_home_value: Median home value (default $200k)
            
        Returns:
            Dict with annual/monthly tax increases and new total
        """
        current_millage = self.request.current_millage_rate
        
        # Current annual tax
        current_annual_tax = (median_home_value * current_millage) / Decimal("1000")
        
        # Additional annual tax from millage increase
        annual_increase = (median_home_value * additional_mills) / Decimal("1000")
        
        # New total annual tax
        new_annual_tax = current_annual_tax + annual_increase
        
        # Monthly impact
        monthly_increase = annual_increase / Decimal("12")
        
        return {
            "median_home_value": float(median_home_value),
            "annual_increase": float(annual_increase.quantize(Decimal("0.01"))),
            "monthly_increase": float(monthly_increase.quantize(Decimal("0.01"))),
            "current_annual_tax": float(current_annual_tax.quantize(Decimal("0.01"))),
            "new_annual_tax": float(new_annual_tax.quantize(Decimal("0.01")))
        }
    
    def _generate_alert_text(
        self,
        status: str,
        deficit: Decimal,
        deficit_percentage: float,
        required_mills: Decimal
    ) -> tuple[str, str]:
        """
        Generate human-readable alert message and recommendation.
        
        Args:
            status: Solvency status (AT_RISK, DEFICIT, CRITICAL)
            deficit: Deficit amount
            deficit_percentage: Deficit as percentage of revenue
            required_mills: Required millage increase
            
        Returns:
            Tuple of (alert_message, recommendation)
        """
        deficit_str = f"${float(deficit):,.0f}"
        pct_str = f"{abs(deficit_percentage):.2f}%"
        mills_str = f"{float(required_mills):.2f}"
        
        if status == "AT_RISK":
            message = (f"Minor deficit of {deficit_str} ({pct_str} of revenue). "
                      f"Monitor closely.")
            recommendation = (f"Consider modest tax increase of {mills_str} mills or "
                            f"identify {deficit_str} in spending efficiencies.")
        
        elif status == "DEFICIT":
            message = (f"Significant deficit of {deficit_str} ({pct_str} of revenue). "
                      f"Tax increase of {mills_str} mills recommended.")
            recommendation = (f"Implement {mills_str} mill tax increase or identify "
                            f"{deficit_str} in spending reductions. Consider phased "
                            f"approach over 2 years.")
        
        elif status == "CRITICAL":
            message = (f"CRITICAL: Severe deficit of {deficit_str} ({pct_str} of revenue). "
                      f"Immediate action required. Tax increase of {mills_str} mills "
                      f"or spending cuts needed.")
            recommendation = (f"URGENT: Implement {mills_str} mill tax increase AND/OR "
                            f"identify significant spending reductions. Consider emergency "
                            f"measures such as hiring freeze, service reductions, or "
                            f"bond issuance for capital costs.")
        
        else:
            # Should not reach here for deficit cases
            message = f"Status: {status}"
            recommendation = "Review budget details for appropriate action."
        
        return message, recommendation
    
    def _analyze_cumulative_deficit(
        self,
        all_projections: List[YearlyProjection]
    ) -> dict:
        """
        Analyze deficit trends across all projection years.
        
        Args:
            all_projections: List of all yearly projections
            
        Returns:
            Dict with cumulative metrics:
            - total_deficit: Cumulative deficit over all years
            - deficit_years: Number of years with deficits
            - average_annual_deficit: Mean deficit per deficit year
            - worst_year: Year with largest deficit
            - worst_year_deficit: Amount of largest deficit
        """
        deficit_years = [p for p in all_projections if p.net_position < 0]
        
        if not deficit_years:
            return {
                'total_deficit': 0,
                'deficit_years': 0,
                'average_annual_deficit': 0,
                'worst_year': None,
                'worst_year_deficit': 0
            }
        
        total_deficit = sum(abs(p.net_position) for p in deficit_years)
        deficit_count = len(deficit_years)
        average_deficit = total_deficit / deficit_count if deficit_count > 0 else 0
        
        # Find worst year
        worst_projection = min(deficit_years, key=lambda p: p.net_position)
        
        return {
            'total_deficit': total_deficit,
            'deficit_years': deficit_count,
            'average_annual_deficit': average_deficit,
            'worst_year': worst_projection.year,
            'worst_year_deficit': abs(worst_projection.net_position)
        }
    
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
        """
        Generate summary statistics for the projection period (Layer C enhanced).
        """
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
        
        # Layer C: Enhanced summary metrics
        deficit_years_list = [p for p in projections if p.net_position < 0]
        at_risk_years = [p.year for p in projections if p.solvency_alert.severity_level == 1]
        deficit_status_years = [p.year for p in projections if p.solvency_alert.severity_level == 2]
        critical_years = [p.year for p in projections if p.solvency_alert.severity_level == 3]
        
        # Find worst year and calculate max required millage
        worst_year_data = None
        max_required_mills = 0
        if deficit_years_list:
            worst_year = min(deficit_years_list, key=lambda p: p.net_position)
            worst_year_data = worst_year.year
            # Get max required millage from all deficit years
            max_required_mills = max(
                (p.solvency_alert.required_additional_mills or 0 for p in deficit_years_list),
                default=0
            )
        
        average_annual_deficit = total_deficit / len(deficit_years_list) if deficit_years_list else 0
        
        return {
            "years_until_insolvency": years_until_insolvency,
            "total_projected_deficit": float(total_deficit),
            "total_projected_surplus": float(total_surplus),
            "final_year_net_position": float(projections[-1].net_position) if projections else 0,
            "avg_annual_revenue_growth": self.assumptions.revenue_growth_rate * 100,
            "avg_annual_expense_growth": self.assumptions.expense_inflation_rate * 100,
            "triggers_fired": len(self.fired_triggers),
            "total_capital_costs": float(total_capital_costs),
            "total_annual_operating_costs": float(total_ongoing_operating_costs),
            # Layer C additions
            "total_cumulative_deficit": float(total_deficit),
            "deficit_years_count": len(deficit_years_list),
            "average_annual_deficit": float(average_annual_deficit),
            "worst_year": worst_year_data,
            "worst_year_deficit": float(abs(min((p.net_position for p in deficit_years_list), default=0))),
            "total_required_millage_increase": float(max_required_mills),
            "critical_years": critical_years,
            "deficit_years": deficit_status_years,
            "at_risk_years": at_risk_years
        }
