"""Pydantic models for projection requests and responses."""
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import List, Optional
from decimal import Decimal


class ProjectionAssumptions(BaseModel):
    """User-defined assumptions for projection calculations."""
    
    population_growth_rate: float = Field(
        ...,
        ge=0.0,
        le=0.10,
        description="Annual population growth rate (0.02 = 2%)"
    )
    expense_inflation_rate: float = Field(
        ...,
        ge=0.0,
        le=0.15,
        description="Annual expense inflation rate (0.03 = 3%)"
    )
    revenue_growth_rate: float = Field(
        ...,
        ge=0.0,
        le=0.10,
        description="Annual revenue growth rate (0.015 = 1.5%)"
    )


class ProjectionRequest(BaseModel):
    """Request model for projection endpoint."""
    
    district_id: int = Field(..., ge=1, description="District identifier")
    start_year: int = Field(..., ge=2020, le=2100, description="Starting year for projection")
    years_to_project: int = Field(..., ge=1, le=50, description="Number of years to project")
    
    # Hardcoded baseline data (Phase 1 - will come from DB in Phase 2)
    current_population: int = Field(50000, ge=1000, description="Current population")
    current_revenue: Decimal = Field(Decimal("25000000"), ge=0, description="Current annual revenue")
    current_expenses: Decimal = Field(Decimal("24000000"), ge=0, description="Current annual expenses")
    total_assessed_value: Decimal = Field(Decimal("1000000000"), ge=0, description="Total property assessed value")
    current_millage_rate: Decimal = Field(Decimal("25.0"), ge=0, description="Current millage rate")
    
    assumptions: ProjectionAssumptions


class SolvencyAlert(BaseModel):
    """Enhanced solvency alert with detailed tax impact analysis (Layer C)."""
    
    # Core status
    status: str = Field(
        ...,
        description="Solvency status: SURPLUS, AT_RISK, DEFICIT, CRITICAL"
    )
    severity_level: int = Field(
        ...,
        ge=0,
        le=3,
        description="Numeric severity: 0=SURPLUS, 1=AT_RISK, 2=DEFICIT, 3=CRITICAL"
    )
    
    # Deficit information
    deficit_amount: Optional[float] = Field(
        None,
        description="Deficit amount (positive number, null if surplus)"
    )
    deficit_percentage: Optional[float] = Field(
        None,
        description="Deficit as percentage of total revenue"
    )
    
    # Tax calculations
    required_additional_mills: Optional[float] = Field(
        None,
        description="Additional millage needed to cover deficit"
    )
    required_new_millage_rate: Optional[float] = Field(
        None,
        description="New total millage rate needed"
    )
    required_tax_hike_percent: Optional[float] = Field(
        None,
        description="Percentage increase in millage rate"
    )
    
    # Resident impact
    tax_impact: Optional[dict] = Field(
        None,
        description="Tax impact on median household"
    )
    
    # Alert metadata
    alert_message: str = Field(
        ...,
        description="Human-readable alert message"
    )
    recommendation: Optional[str] = Field(
        None,
        description="Actionable recommendation for policymakers"
    )
    
    # Cumulative analysis (populated for final year only)
    cumulative_deficit: Optional[float] = Field(
        None,
        description="Total deficit across all projection years"
    )
    deficit_years_count: Optional[int] = Field(
        None,
        description="Number of years with deficits"
    )
    
    model_config = ConfigDict(
        json_encoders={Decimal: float}
    )


class YearlyProjection(BaseModel):
    """Projection data for a single fiscal year."""
    
    year: int
    population: int
    revenue: float  # Changed from Decimal for JSON serialization
    expenses: float  # Changed from Decimal for JSON serialization
    net_position: float  # Changed from Decimal for JSON serialization
    solvency_alert: SolvencyAlert
    triggered_events: List[str] = Field(default_factory=list)
    
    model_config = ConfigDict(
        json_encoders={Decimal: float}
    )


class ProjectionResponse(BaseModel):
    """Response model containing all yearly projections."""
    
    district_id: int
    start_year: int
    projections: List[YearlyProjection]
    fiscal_cliff_year: Optional[int] = Field(None, description="First year with deficit, or None if solvent")
    summary: dict = Field(default_factory=dict)
