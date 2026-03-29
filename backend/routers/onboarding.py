from fastapi import APIRouter, HTTPException
from models.onboarding import OnboardingRequest, OnboardingResponse
from services.onboarding_service import process_onboarding

router = APIRouter()


@router.post("", response_model=OnboardingResponse, status_code=201)
def onboard_user(payload: OnboardingRequest) -> OnboardingResponse:
    """
    Create a FIRE profile for a new user.

    Accepts personal financial details and returns a readiness score,
    savings capacity, and personalized next steps.
    """
    try:
        return process_onboarding(payload)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
