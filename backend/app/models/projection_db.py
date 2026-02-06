"""
Enhanced projection request models with database integration.
Phase 2: Database-driven projections.
"""
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from decimal import Decimal


class DatabaseProjectionRequest(BaseModel):
    """
    Simplified projection request that fetches historical data from database.
    
    This model only requires the district ID and projection parameters.
    Historical baseline data is automatically retrieved from the database.
    """
    
    district_id: str = Field(..., description="District UUID or name")
    years_to_project: int = Field(..., ge=1, le=50, description="Number of years to project")
    
    # Growth assumptions
    population_growth_rate: float = Field(
        ...,
        ge=0.0,
        le=0.10,
        description="Annual population growth rate (0.025 = 2.5%)"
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
        description="Annual revenue growth rate (0.02 = 2%)"
    )
    
    # Optional overrides (if not provided, uses database values)
    start_year: Optional[int] = Field(None, ge=2020, le=2100, description="Starting year (defaults to latest historical + 1)")
    baseline_population: Optional[int] = Field(None, gt=0, description="Override baseline population")
    baseline_revenue: Optional[Decimal] = Field(None, gt=0, description="Override baseline revenue")
    baseline_expenses: Optional[Decimal] = Field(None, gt=0, description="Override baseline expenses")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "district_id": "Sample County",
                "years_to_project": 20,
                "population_growth_rate": 0.025,
                "expense_inflation_rate": 0.03,
                "revenue_growth_rate": 0.02
            }
        }
    )


class ScenarioProjectionRequest(BaseModel):
    """
    Run projection using a saved scenario's assumptions.
    Fetches both historical data and scenario parameters from database.
    """
    
    scenario_id: str = Field(..., description="Scenario UUID")
    years_to_project: Optional[int] = Field(None, ge=1, le=50, description="Override scenario's years_to_project")
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "scenario_id": "550e8400-e29b-41d4-a716-446655440000",
                "years_to_project": 25
            }
        }
    )
