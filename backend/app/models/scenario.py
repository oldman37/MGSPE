"""Scenario Pydantic models for API validation."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class ScenarioBase(BaseModel):
    """Base scenario model."""
    name: str = Field(..., description="Name of the scenario")
    description: Optional[str] = Field(None, description="Detailed description of the scenario")
    district_id: str = Field(..., description="ID of the associated district")
    population_growth_rate: float = Field(..., ge=0, le=1, description="Annual population growth rate (0-1)")
    revenue_growth_rate: float = Field(..., ge=0, le=1, description="Annual revenue growth rate (0-1)")
    expense_inflation_rate: float = Field(..., ge=0, le=1, description="Annual expense inflation rate (0-1)")
    years_to_project: int = Field(..., ge=1, le=100, description="Number of years to project (1-100)")


class ScenarioCreate(ScenarioBase):
    """Model for creating a new scenario."""
    pass


class ScenarioUpdate(BaseModel):
    """Model for updating an existing scenario."""
    name: Optional[str] = Field(None, description="Updated name")
    description: Optional[str] = Field(None, description="Updated description")
    population_growth_rate: Optional[float] = Field(None, ge=0, le=1, description="Updated population growth rate")
    revenue_growth_rate: Optional[float] = Field(None, ge=0, le=1, description="Updated revenue growth rate")
    expense_inflation_rate: Optional[float] = Field(None, ge=0, le=1, description="Updated expense inflation rate")
    years_to_project: Optional[int] = Field(None, ge=1, le=100, description="Updated projection years")


class ScenarioSchema(ScenarioBase):
    """Complete scenario model with metadata."""
    id: str = Field(..., description="Unique scenario identifier (UUID)")
    created_at: datetime = Field(..., description="Timestamp when scenario was created")
    updated_at: datetime = Field(..., description="Timestamp when scenario was last updated")
    
    model_config = ConfigDict(from_attributes=True)
