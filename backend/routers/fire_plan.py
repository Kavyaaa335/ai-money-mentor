from fastapi import APIRouter, HTTPException
from models.fire_plan import FirePlanRequest, FirePlanResponse
from services.fire_plan_service import calculate_fire_plan

router = APIRouter()


@router.post("", response_model=FirePlanResponse)
def get_fire_plan(payload: FirePlanRequest) -> FirePlanResponse:
    """
    Generate a detailed FIRE retirement projection.

    Returns your FIRE number, year-by-year portfolio projections,
    inflation-adjusted targets, and actionable recommendations.
    """
    try:
        return calculate_fire_plan(payload)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
