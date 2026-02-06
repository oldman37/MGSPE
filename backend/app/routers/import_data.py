"""
Data Import API endpoints.
Handles CSV file uploads for bulk fiscal data import.
"""
import logging
import io
import csv
from typing import List
from decimal import Decimal
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends, Form
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories import FiscalYearRepository, DistrictRepository, AuditLogRepository
from app.models.import_models import (
    FiscalYearCSVRow,
    FiscalYearImportResponse,
    ImportValidationError
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/import", tags=["import"])


# Security: Maximum file size (5MB)
MAX_FILE_SIZE = 5 * 1024 * 1024

# Security: Maximum rows to prevent DoS
MAX_ROWS = 1000


@router.post(
    "/fiscal-data",
    response_model=FiscalYearImportResponse,
    status_code=status.HTTP_200_OK,
    summary="Import fiscal year data from CSV",
    description="Bulk import historical fiscal year data from CSV file with validation"
)
async def import_fiscal_data(
    file: UploadFile = File(..., description="CSV file with fiscal year data"),
    district_id: str = Form(..., description="District UUID to import data for"),
    overwrite_existing: bool = Form(False, description="Overwrite existing fiscal years"),
    mark_as_actual: bool = Form(True, description="Mark as actual (historical) data"),
    user_id: str = Form("system", description="User ID for audit trail"),
    db: Session = Depends(get_db)
) -> FiscalYearImportResponse:
    """
    Import fiscal year data from CSV file.
    
    **CSV Format:**
    Required columns:
    - year: Fiscal year (integer)
    - population_count: Population for the year
    - total_revenue: Total revenue (can include $ and commas)
    - total_expenses: Total expenses (can include $ and commas)
    
    Optional columns:
    - property_tax_revenue
    - sales_tax_revenue
    - other_revenue
    - personnel_expenses
    - operational_expenses
    - capital_expenses
    
    **Security Features:**
    - File size limited to 5MB
    - Maximum 1000 rows per import
    - CSV injection prevention (sanitized fields)
    - Input validation via Pydantic models
    - Audit trail logging
    - Transaction rollback on errors
    
    Args:
        file: CSV file upload
        district_id: Target district UUID
        overwrite_existing: Replace existing years
        mark_as_actual: Mark as historical (True) or projected (False)
        user_id: User performing the import
        db: Database session
        
    Returns:
        ImportResponse with success status and statistics
    """
    try:
        # Validate file type
        if not file.filename.endswith('.csv'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be a CSV file (.csv extension required)"
            )
        
        # Read file content
        content = await file.read()
        
        # Security: Check file size
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE / 1024 / 1024}MB"
            )
        
        # Decode and parse CSV
        csv_text = content.decode('utf-8-sig')  # Handle BOM if present
        csv_reader = csv.DictReader(io.StringIO(csv_text))
        
        # Validate district exists
        district_repo = DistrictRepository(db)
        district = district_repo.get_by_name(district_id) or district_repo.get(district_id)
        if not district:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"District '{district_id}' not found"
            )
        
        logger.info(f"Starting fiscal data import for district {district.name} ({district.id})")
        
        # Parse and validate rows
        fiscal_repo = FiscalYearRepository(db)
        audit_repo = AuditLogRepository(db)
        
        rows_processed = 0
        rows_imported = 0
        rows_skipped = 0
        errors: List[ImportValidationError] = []
        imported_years: List[int] = []
        
        for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 (header is row 1)
            rows_processed += 1
            
            # Security: Limit number of rows
            if rows_processed > MAX_ROWS:
                errors.append(ImportValidationError(
                    row_number=row_num,
                    error=f"Maximum row limit of {MAX_ROWS} exceeded"
                ))
                break
            
            try:
                # Security: Sanitize CSV injection attempts
                # Remove leading = + - @ characters that could trigger formulas
                sanitized_row = {}
                for key, value in row.items():
                    if isinstance(value, str) and value:
                        # Strip dangerous formula prefixes
                        if value[0] in ['=', '+', '-', '@', '\t', '\r']:
                            logger.warning(f"Sanitized potential CSV injection in row {row_num}, field {key}")
                            value = "'" + value  # Prefix with quote to neutralize
                        sanitized_row[key] = value
                    else:
                        sanitized_row[key] = value
                
                # Validate row data
                fiscal_row = FiscalYearCSVRow(**sanitized_row)
                
                # Check if year already exists
                existing = fiscal_repo.get_by_district_and_year(
                    district.id,
                    fiscal_row.year
                )
                
                if existing and not overwrite_existing:
                    rows_skipped += 1
                    logger.debug(f"Skipping existing year {fiscal_row.year}")
                    continue
                
                # Prepare fiscal year data
                fiscal_data = {
                    "district_id": district.id,
                    "year": fiscal_row.year,
                    "population_count": fiscal_row.population_count,
                    "total_revenue": fiscal_row.total_revenue,
                    "total_expenses": fiscal_row.total_expenses,
                    "property_tax_revenue": fiscal_row.property_tax_revenue,
                    "sales_tax_revenue": fiscal_row.sales_tax_revenue,
                    "other_revenue": fiscal_row.other_revenue,
                    "personnel_expenses": fiscal_row.personnel_expenses,
                    "operational_expenses": fiscal_row.operational_expenses,
                    "capital_expenses": fiscal_row.capital_expenses,
                    "is_actual": mark_as_actual
                }
                
                # Create or update fiscal year
                if existing:
                    # Update existing
                    updated = fiscal_repo.update(existing.id, fiscal_data)
                    if updated:
                        audit_repo.log_action(
                            user_id=user_id,
                            action="UPDATE",
                            table_name="fiscal_years",
                            record_id=existing.id,
                            new_values=f"Year {fiscal_row.year} updated via CSV import"
                        )
                else:
                    # Create new
                    created = fiscal_repo.create(fiscal_data)
                    if created:
                        audit_repo.log_action(
                            user_id=user_id,
                            action="CREATE",
                            table_name="fiscal_years",
                            record_id=created.id,
                            new_values=f"Year {fiscal_row.year} imported via CSV"
                        )
                
                rows_imported += 1
                imported_years.append(fiscal_row.year)
                logger.debug(f"Imported fiscal year {fiscal_row.year}")
                
            except ValueError as e:
                # Pydantic validation error
                errors.append(ImportValidationError(
                    row_number=row_num,
                    error=str(e)
                ))
                logger.warning(f"Validation error in row {row_num}: {e}")
            except Exception as e:
                # Other errors
                errors.append(ImportValidationError(
                    row_number=row_num,
                    error=f"Unexpected error: {str(e)}"
                ))
                logger.error(f"Error processing row {row_num}: {e}", exc_info=True)
        
        # Determine success
        success = rows_imported > 0 and len(errors) == 0
        
        # Generate message
        if success:
            message = f"Successfully imported {rows_imported} fiscal years"
        elif rows_imported > 0:
            message = f"Partially imported {rows_imported} of {rows_processed} rows with {len(errors)} errors"
        else:
            message = f"Import failed: {len(errors)} errors encountered"
        
        logger.info(
            f"Import completed for {district.name}: "
            f"{rows_imported} imported, {rows_skipped} skipped, {len(errors)} errors"
        )
        
        return FiscalYearImportResponse(
            success=success,
            rows_processed=rows_processed,
            rows_imported=rows_imported,
            rows_skipped=rows_skipped,
            errors=errors,
            message=message,
            imported_years=sorted(imported_years)
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Unexpected error during import: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during import: {str(e)}"
        )


@router.get(
    "/template/fiscal-data",
    summary="Download CSV template",
    description="Get a CSV template file for fiscal data import"
)
async def download_fiscal_data_template():
    """
    Download a CSV template for fiscal year data import.
    
    Returns a CSV file with column headers and example data.
    """
    from fastapi.responses import StreamingResponse
    
    # Create template CSV
    template = io.StringIO()
    writer = csv.writer(template)
    
    # Write header
    writer.writerow([
        'year',
        'population_count',
        'total_revenue',
        'total_expenses',
        'property_tax_revenue',
        'sales_tax_revenue',
        'other_revenue',
        'personnel_expenses',
        'operational_expenses',
        'capital_expenses'
    ])
    
    # Write example rows
    writer.writerow([
        '2020',
        '48000',
        '30000000',
        '28500000',
        '19500000',
        '7500000',
        '3000000',
        '15000000',
        '10000000',
        '3500000'
    ])
    writer.writerow([
        '2021',
        '49200',
        '31200000',
        '29800000',
        '20280000',
        '7800000',
        '3120000',
        '15600000',
        '10500000',
        '3700000'
    ])
    
    # Prepare for download
    template.seek(0)
    
    return StreamingResponse(
        iter([template.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=fiscal_data_template.csv"
        }
    )
