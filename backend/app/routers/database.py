"""Database management API endpoints for districts and scenarios."""
import logging
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from typing import List
from uuid import uuid4

from app.database import get_db
from app.repositories import DistrictRepository, ScenarioRepository, FiscalYearRepository, CapitalTriggerRepository
from app.models.district import DistrictSchema, DistrictCreate
from app.models.scenario import ScenarioSchema, ScenarioCreate, ScenarioUpdate
from app.models.database import District, FiscalYear, CapitalTrigger

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/db", tags=["database"])


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Database health check"
)
async def health_check(db: Session = Depends(get_db)):
    """Check database connectivity and return basic stats."""
    try:
        from app.models.database import District, FiscalYear, CapitalTrigger
        
        # Count records directly from database
        districts_count = db.query(District).count()
        fiscal_years_count = db.query(FiscalYear).count()
        triggers_count = db.query(CapitalTrigger).count()
        
        return {
            "status": "healthy",
            "database_url": "./mgspe.db",
            "tables": {
                "districts": districts_count,
                "fiscal_years": fiscal_years_count,
                "capital_triggers": triggers_count
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database health check failed: {str(e)}"
        )


@router.get(
    "/districts",
    response_model=List[DistrictSchema],
    status_code=status.HTTP_200_OK,
    summary="Get all districts"
)
async def get_districts(db: Session = Depends(get_db)):
    """Retrieve all districts from the database."""
    try:
        repo = DistrictRepository(db)
        districts = repo.get_all()
        return districts
    except Exception as e:
        logger.error(f"Error fetching districts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch districts: {str(e)}"
        )


@router.get(
    "/districts/{district_id}",
    response_model=DistrictSchema,
    status_code=status.HTTP_200_OK,
    summary="Get district by ID"
)
async def get_district(district_id: str, db: Session = Depends(get_db)):
    """Retrieve a specific district by ID."""
    try:
        repo = DistrictRepository(db)
        district = repo.get_by_id(district_id)
        if not district:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"District with ID {district_id} not found"
            )
        return district
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching district {district_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch district: {str(e)}"
        )


@router.get(
    "/scenarios",
    response_model=List[ScenarioSchema],
    status_code=status.HTTP_200_OK,
    summary="Get all scenarios"
)
async def get_scenarios(db: Session = Depends(get_db)):
    """Retrieve all saved scenarios."""
    try:
        repo = ScenarioRepository(db)
        scenarios = repo.get_all()
        return scenarios
    except Exception as e:
        logger.error(f"Error fetching scenarios: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch scenarios: {str(e)}"
        )


@router.get(
    "/scenarios/{scenario_id}",
    response_model=ScenarioSchema,
    status_code=status.HTTP_200_OK,
    summary="Get scenario by ID"
)
async def get_scenario(scenario_id: str, db: Session = Depends(get_db)):
    """Retrieve a specific scenario by ID."""
    try:
        repo = ScenarioRepository(db)
        scenario = repo.get_by_id(scenario_id)
        if not scenario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Scenario with ID {scenario_id} not found"
            )
        return scenario
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching scenario {scenario_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch scenario: {str(e)}"
        )


@router.post(
    "/scenarios",
    response_model=ScenarioSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Create new scenario"
)
async def create_scenario(scenario: ScenarioCreate, db: Session = Depends(get_db)):
    """Create a new projection scenario."""
    try:
        repo = ScenarioRepository(db)
        new_scenario = repo.create(scenario)
        return new_scenario
    except Exception as e:
        logger.error(f"Error creating scenario: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create scenario: {str(e)}"
        )


@router.put(
    "/scenarios/{scenario_id}",
    response_model=ScenarioSchema,
    status_code=status.HTTP_200_OK,
    summary="Update scenario"
)
async def update_scenario(
    scenario_id: str,
    scenario_update: ScenarioUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing scenario."""
    try:
        repo = ScenarioRepository(db)
        updated_scenario = repo.update(scenario_id, scenario_update)
        if not updated_scenario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Scenario with ID {scenario_id} not found"
            )
        return updated_scenario
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating scenario {scenario_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update scenario: {str(e)}"
        )


@router.delete(
    "/scenarios/{scenario_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete scenario"
)
async def delete_scenario(scenario_id: str, db: Session = Depends(get_db)):
    """Delete a scenario."""
    try:
        repo = ScenarioRepository(db)
        deleted = repo.delete(scenario_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Scenario with ID {scenario_id} not found"
            )
        return None
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting scenario {scenario_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete scenario: {str(e)}"
        )

# CRUD API Router (without /db prefix for direct resource access)
crud_router = APIRouter(tags=["CRUD"])


# ===== DISTRICT CRUD ENDPOINTS =====

@crud_router.post(
    "/districts/",
    response_model=DistrictSchema,
    status_code=status.HTTP_200_OK,
    summary="Create new district"
)
async def create_district(district: DistrictCreate, db: Session = Depends(get_db)):
    """Create a new district."""
    try:
        repo = DistrictRepository(db)
        
        # Create district data dict
        district_data = {
            "id": str(uuid4()),
            "name": district.name,
            "state": district.state,
            "population_count": district.population,  # Map to correct column
            "total_assessed_property_value": district.taxable_value,  # Map to correct column
            "current_millage_rate": district.current_millage_rate
        }
        
        new_district = repo.create(district_data)
        return new_district
    except Exception as e:
        logger.error(f"Error creating district: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create district: {str(e)}"
        )


@crud_router.get(
    "/districts/",
    response_model=List[DistrictSchema],
    status_code=status.HTTP_200_OK,
    summary="List all districts"
)
async def list_districts(db: Session = Depends(get_db)):
    """Retrieve all districts."""
    try:
        repo = DistrictRepository(db)
        return repo.get_all()
    except Exception as e:
        logger.error(f"Error listing districts: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list districts: {str(e)}"
        )


@crud_router.get(
    "/districts/{district_id}",
    response_model=DistrictSchema,
    status_code=status.HTTP_200_OK,
    summary="Get district by ID"
)
async def get_district_by_id(district_id: str, db: Session = Depends(get_db)):
    """Retrieve a specific district by ID."""
    try:
        repo = DistrictRepository(db)
        district = repo.get_by_id(district_id)
        if not district:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"District with ID {district_id} not found"
            )
        return district
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching district {district_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch district: {str(e)}"
        )


@crud_router.put(
    "/districts/{district_id}",
    response_model=DistrictSchema,
    status_code=status.HTTP_200_OK,
    summary="Update district"
)
async def update_district(district_id: str, district_data: dict, db: Session = Depends(get_db)):
    """Update an existing district."""
    try:
        repo = DistrictRepository(db)
        
        # Map API fields to database fields
        update_data = {}
        if "population" in district_data:
            update_data["population_count"] = district_data["population"]
        if "taxable_value" in district_data:
            update_data["total_assessed_property_value"] = district_data["taxable_value"]
        if "current_millage_rate" in district_data:
            update_data["current_millage_rate"] = district_data["current_millage_rate"]
        if "name" in district_data:
            update_data["name"] = district_data["name"]
        if "state" in district_data:
            update_data["state"] = district_data["state"]
        
        updated_district = repo.update(district_id, update_data)
        if not updated_district:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"District with ID {district_id} not found"
            )
        return updated_district
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating district {district_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update district: {str(e)}"
        )


@crud_router.delete(
    "/districts/{district_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete district"
)
async def delete_district(district_id: str, db: Session = Depends(get_db)):
    """Delete a district."""
    try:
        repo = DistrictRepository(db)
        deleted = repo.delete(district_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"District with ID {district_id} not found"
            )
        return {"message": "District deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting district {district_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete district: {str(e)}"
        )


# ===== FISCAL YEAR CRUD ENDPOINTS =====

@crud_router.post(
    "/fiscal-years/",
    status_code=status.HTTP_200_OK,
    summary="Create new fiscal year"
)
async def create_fiscal_year(fy_data: dict, db: Session = Depends(get_db)):
    """Create a new fiscal year record."""
    try:
        repo = FiscalYearRepository(db)
        
        # Map API fields to database fields
        fiscal_year_data = {
            "id": str(uuid4()),
            "district_id": fy_data["district_id"],
            "year": fy_data["year"],
            "population_count": fy_data.get("population", 0),
            "total_revenue": fy_data.get("total_revenue", 0),
            "total_expenses": fy_data.get("total_expenses", 0),
            "property_tax_revenue": fy_data.get("property_tax_revenue"),
            "is_actual": fy_data.get("is_actual", True)
        }
        
        # Add optional fields if provided
        optional_fields = [
            "sales_tax_revenue", "other_revenue", "personnel_expenses",
            "operational_expenses", "capital_expenses"
        ]
        for field in optional_fields:
            if field in fy_data:
                fiscal_year_data[field] = fy_data[field]
        
        new_fy = repo.create(fiscal_year_data)
        return new_fy
    except Exception as e:
        logger.error(f"Error creating fiscal year: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create fiscal year: {str(e)}"
        )


@crud_router.get(
    "/fiscal-years/district/{district_id}",
    status_code=status.HTTP_200_OK,
    summary="Get fiscal years for district"
)
async def get_fiscal_years_by_district(district_id: str, db: Session = Depends(get_db)):
    """Retrieve all fiscal years for a specific district."""
    try:
        repo = FiscalYearRepository(db)
        fiscal_years = repo.get_by_district(district_id)
        return fiscal_years
    except Exception as e:
        logger.error(f"Error fetching fiscal years for district {district_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch fiscal years: {str(e)}"
        )


# ===== CAPITAL TRIGGER CRUD ENDPOINTS =====

@crud_router.post(
    "/capital-triggers/",
    status_code=status.HTTP_200_OK,
    summary="Create new capital trigger"
)
async def create_capital_trigger(trigger_data: dict, db: Session = Depends(get_db)):
    """Create a new capital trigger."""
    try:
        repo = CapitalTriggerRepository(db)
        
        # Map API fields to database fields
        capital_trigger_data = {
            "id": str(uuid4()),
            "district_id": trigger_data["district_id"],
            "name": trigger_data.get("description", "Capital Trigger"),
            "description": trigger_data.get("description"),
            "trigger_population": trigger_data.get("population_threshold", trigger_data.get("trigger_population", 50000)),
            "capital_cost": trigger_data.get("capital_cost", 0),
            "annual_operating_cost": trigger_data.get("annual_operating_cost", 0),
            "is_triggered": False
        }
        
        new_trigger = repo.create(capital_trigger_data)
        return new_trigger
    except Exception as e:
        logger.error(f"Error creating capital trigger: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create capital trigger: {str(e)}"
        )