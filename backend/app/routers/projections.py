"""Projection API endpoints."""
import logging
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from decimal import Decimal

from app.models.projection import ProjectionRequest, ProjectionResponse, ProjectionAssumptions
from app.models.projection_db import DatabaseProjectionRequest, ScenarioProjectionRequest
from app.services.projection_engine import ProjectionEngine
from app.database import get_db
from app.repositories import (
    CapitalTriggerRepository, 
    DistrictRepository, 
    FiscalYearRepository,
    ScenarioRepository
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/projections", tags=["projections"])


@router.post(
    "/project",
    response_model=ProjectionResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate fiscal projection with Layer B capital triggers",
    description="Calculate multi-year fiscal projections based on growth assumptions and population-based capital triggers"
)
async def create_projection(
    request: ProjectionRequest,
    db: Session = Depends(get_db)
) -> ProjectionResponse:
    """
    Generate a fiscal projection for a district with Layer B capital trigger detection.
    
    Layer A: Projects revenue/expense growth using compound interest models.
    Layer B: Detects population thresholds and applies capital/operating costs.
    
    **Note**: This endpoint requires manual input of baseline data.
    Use `/project-from-db` for automatic database integration.
    
    **Security Note**: Input validation is handled by Pydantic models.
    All numeric inputs are range-checked to prevent unrealistic values.
    
    Args:
        request: Projection parameters and assumptions
        db: Database session (injected)
        
    Returns:
        ProjectionResponse with yearly projections, triggered events, and summary
        
    Raises:
        HTTPException: If calculation fails
    """
    try:
        logger.info(f"Received projection request for district {request.district_id}")
        
        # Fetch capital triggers from database (Layer B)
        trigger_repo = CapitalTriggerRepository(db)
        db_triggers = trigger_repo.get_by_district(
            str(request.district_id),
            pending_only=True  # Only get unfired triggers
        )
        
        # Convert to dictionary format for engine
        capital_triggers = []
        for trigger in db_triggers:
            capital_triggers.append({
                'id': trigger.id,
                'name': trigger.name,
                'description': trigger.description or trigger.name,
                'trigger_population': trigger.trigger_population,
                'capital_cost': float(trigger.capital_cost),
                'annual_operating_cost': float(trigger.annual_operating_cost)
            })
        
        logger.info(f"Loaded {len(capital_triggers)} pending capital triggers")
        
        # Initialize projection engine with triggers
        engine = ProjectionEngine(request, capital_triggers=capital_triggers)
        
        # Calculate projections
        result = engine.calculate_projection()
        
        logger.info(
            f"Projection completed. Fiscal cliff: {result.fiscal_cliff_year or 'None detected'}, "
            f"Triggers fired: {len(engine.fired_triggers)}"
        )
        
        return result
        
    except ValueError as e:
        logger.error(f"Validation error in projection: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid input data: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error in projection: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while calculating the projection"
        )


@router.post(
    "/project-from-db",
    response_model=ProjectionResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate projection using database historical data",
    description="Automatically fetch historical data from database and run projection with Layer A & B"
)
async def create_projection_from_db(
    request: DatabaseProjectionRequest,
    db: Session = Depends(get_db)
) -> ProjectionResponse:
    """
    Generate projection using historical data from the database.
    
    This endpoint automatically:
    1. Fetches the district from the database
    2. Retrieves the latest historical fiscal year as baseline
    3. Loads pending capital triggers
    4. Runs Layer A (growth) and Layer B (triggers) projections
    
    **Advantages over `/project`:**
    - No need to manually specify baseline population/revenue/expenses
    - Automatically uses most recent historical data
    - Ensures consistency with imported fiscal data
    
    Args:
        request: Simplified projection request (district + assumptions only)
        db: Database session
        
    Returns:
        ProjectionResponse with projections
        
    Raises:
        HTTPException: If district not found or no historical data exists
    """
    try:
        logger.info(f"Database-integrated projection request for: {request.district_id}")
        
        # Get district
        district_repo = DistrictRepository(db)
        district = (
            district_repo.get_by_name(request.district_id) or 
            district_repo.get(request.district_id)
        )
        
        if not district:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"District '{request.district_id}' not found"
            )
        
        logger.info(f"Found district: {district.name} ({district.id})")
        
        # Get latest historical fiscal year as baseline
        fiscal_repo = FiscalYearRepository(db)
        latest_historical = fiscal_repo.get_latest_historical(district.id)
        
        if not latest_historical:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No historical fiscal data found for district '{district.name}'. Import data first."
            )
        
        logger.info(f"Using baseline from year {latest_historical.year}")
        
        # Determine start year (latest historical + 1, or user override)
        start_year = request.start_year or (latest_historical.year + 1)
        
        # Use database values or user overrides
        baseline_population = request.baseline_population or latest_historical.population_count
        baseline_revenue = request.baseline_revenue or latest_historical.total_revenue
        baseline_expenses = request.baseline_expenses or latest_historical.total_expenses
        
        # Fetch capital triggers
        trigger_repo = CapitalTriggerRepository(db)
        db_triggers = trigger_repo.get_by_district(district.id, pending_only=True)
        
        capital_triggers = []
        for trigger in db_triggers:
            capital_triggers.append({
                'id': trigger.id,
                'name': trigger.name,
                'description': trigger.description or trigger.name,
                'trigger_population': trigger.trigger_population,
                'capital_cost': float(trigger.capital_cost),
                'annual_operating_cost': float(trigger.annual_operating_cost)
            })
        
        logger.info(
            f"Baseline: Pop={baseline_population:,}, Rev=${baseline_revenue:,.0f}, "
            f"Exp=${baseline_expenses:,.0f}, Triggers={len(capital_triggers)}"
        )
        
        # Build standard ProjectionRequest
        projection_request = ProjectionRequest(
            district_id=1,  # Placeholder for legacy compatibility
            start_year=start_year,
            years_to_project=request.years_to_project,
            current_population=baseline_population,
            current_revenue=Decimal(str(baseline_revenue)),
            current_expenses=Decimal(str(baseline_expenses)),
            total_assessed_value=Decimal(str(district.total_assessed_property_value)),
            current_millage_rate=Decimal(str(district.current_millage_rate)),
            assumptions=ProjectionAssumptions(
                population_growth_rate=request.population_growth_rate,
                revenue_growth_rate=request.revenue_growth_rate,
                expense_inflation_rate=request.expense_inflation_rate
            )
        )
        
        # Run projection engine
        engine = ProjectionEngine(projection_request, capital_triggers=capital_triggers)
        result = engine.calculate_projection()
        
        # Update district_id in response to use actual UUID
        result.district_id = district.id
        
        logger.info(
            f"Projection completed for {district.name}. "
            f"Fiscal cliff: {result.fiscal_cliff_year or 'None'}, "
            f"Triggers fired: {len(engine.fired_triggers)}"
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in database projection: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred: {str(e)}"
        )


@router.post(
    "/project-from-scenario",
    response_model=ProjectionResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate projection from saved scenario",
    description="Run projection using assumptions from a saved scenario"
)
async def create_projection_from_scenario(
    request: ScenarioProjectionRequest,
    db: Session = Depends(get_db)
) -> ProjectionResponse:
    """
    Generate projection using a saved scenario's assumptions.
    
    Fetches scenario from database and uses its growth assumptions
    along with the district's historical data.
    
    Args:
        request: Scenario ID and optional overrides
        db: Database session
        
    Returns:
        ProjectionResponse
        
    Raises:
        HTTPException: If scenario not found
    """
    try:
        # Get scenario
        scenario_repo = ScenarioRepository(db)
        scenario = scenario_repo.get(request.scenario_id)
        
        if not scenario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Scenario '{request.scenario_id}' not found"
            )
        
        logger.info(f"Running projection for scenario: {scenario.name}")
        
        # Build database projection request using scenario assumptions
        db_request = DatabaseProjectionRequest(
            district_id=scenario.district_id,
            years_to_project=request.years_to_project or scenario.years_to_project,
            population_growth_rate=float(scenario.assumed_pop_growth_rate),
            revenue_growth_rate=float(scenario.assumed_revenue_growth_rate),
            expense_inflation_rate=float(scenario.assumed_inflation_rate),
            start_year=scenario.start_year
        )
        
        # Delegate to project_from_db
        return await create_projection_from_db(db_request, db)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in scenario projection: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred: {str(e)}"
        )


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Health check",
    description="Verify the projection service is operational"
)
async def health_check():
    """Simple health check endpoint."""
    return {
        "status": "healthy",
        "service": "projection-engine",
        "version": "1.0.0",
        "features": ["layer-a-growth", "layer-b-triggers", "database-integration"]
    }
