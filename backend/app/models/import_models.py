"""
Pydantic models for CSV import operations.
Phase 2: Data import validation and sanitization.
"""
from typing import Optional, List
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict
from datetime import datetime


class FiscalYearCSVRow(BaseModel):
    """Single row from fiscal year CSV import."""
    
    year: int = Field(..., ge=1900, le=2100, description="Fiscal year")
    population_count: int = Field(..., gt=0, description="Population for the year")
    total_revenue: Decimal = Field(..., gt=0, description="Total revenue")
    total_expenses: Decimal = Field(..., gt=0, description="Total expenses")
    
    # Optional detailed breakdown
    property_tax_revenue: Optional[Decimal] = Field(None, ge=0)
    sales_tax_revenue: Optional[Decimal] = Field(None, ge=0)
    other_revenue: Optional[Decimal] = Field(None, ge=0)
    personnel_expenses: Optional[Decimal] = Field(None, ge=0)
    operational_expenses: Optional[Decimal] = Field(None, ge=0)
    capital_expenses: Optional[Decimal] = Field(None, ge=0)
    
    @field_validator('total_revenue', 'total_expenses', mode='before')
    @classmethod
    def clean_currency(cls, v):
        """Remove currency symbols and commas from strings."""
        if isinstance(v, str):
            # Remove $, commas, and whitespace
            v = v.replace('$', '').replace(',', '').strip()
        return v
    
    @model_validator(mode='after')
    def validate_revenue_breakdown(self):
        """Validate that revenue breakdown sums to total if provided."""
        if all([self.property_tax_revenue, self.sales_tax_revenue, self.other_revenue]):
            breakdown_sum = (
                self.property_tax_revenue + 
                self.sales_tax_revenue + 
                self.other_revenue
            )
            # Allow small rounding differences
            if abs(breakdown_sum - self.total_revenue) > Decimal("0.01"):
                raise ValueError(
                    f"Revenue breakdown ({breakdown_sum}) does not match total_revenue ({self.total_revenue})"
                )
        return self
    
    @model_validator(mode='after')
    def validate_expense_breakdown(self):
        """Validate that expense breakdown sums to total if provided."""
        if all([self.personnel_expenses, self.operational_expenses, self.capital_expenses]):
            breakdown_sum = (
                self.personnel_expenses + 
                self.operational_expenses + 
                self.capital_expenses
            )
            # Allow small rounding differences
            if abs(breakdown_sum - self.total_expenses) > Decimal("0.01"):
                raise ValueError(
                    f"Expense breakdown ({breakdown_sum}) does not match total_expenses ({self.total_expenses})"
                )
        return self


class FiscalYearImportRequest(BaseModel):
    """Request model for fiscal year CSV import."""
    
    district_id: str = Field(..., description="District UUID to import data for")
    overwrite_existing: bool = Field(
        default=False, 
        description="Whether to overwrite existing fiscal years"
    )
    mark_as_actual: bool = Field(
        default=True,
        description="Mark imported data as actual (historical) vs projected"
    )


class ImportValidationError(BaseModel):
    """Validation error for a single row."""
    
    row_number: int
    field: Optional[str] = None
    error: str


class FiscalYearImportResponse(BaseModel):
    """Response model for fiscal year import."""
    
    success: bool
    rows_processed: int
    rows_imported: int
    rows_skipped: int
    errors: List[ImportValidationError] = []
    message: str
    imported_years: List[int] = []
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "rows_processed": 10,
                "rows_imported": 10,
                "rows_skipped": 0,
                "errors": [],
                "message": "Successfully imported 10 fiscal years",
                "imported_years": [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
            }
        }
    )
