"""District Pydantic models for API validation."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal
from datetime import datetime


class DistrictBase(BaseModel):
    """Base district model."""
    name: str = Field(..., description="Name of the school district or municipality")
    state: str = Field(default="MI", description="State abbreviation")
    population: int = Field(default=0, gt=-1, description="Current population (from latest fiscal year)")
    taxable_value: float = Field(default=0, gt=-1, description="Total taxable property value")
    current_millage_rate: float = Field(..., gt=0, description="Current millage rate (mills)")


class DistrictCreate(DistrictBase):
    """Model for creating a new district."""
    pass


class DistrictSchema(BaseModel):
    """Complete district model with ID and computed fields."""
    id: str = Field(..., description="Unique district identifier (UUID)")
    name: str = Field(..., description="Name of the district")
    state: str = Field(default="MI", description="State abbreviation")
    population: int = Field(..., description="Current population")
    taxable_value: float = Field(..., description="Total taxable property value")
    current_millage_rate: float = Field(..., description="Current millage rate (mills)")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    model_config = ConfigDict(from_attributes=True)
