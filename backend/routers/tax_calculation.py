from fastapi import APIRouter, HTTPException
from models.tax_calculation import TaxCalculationRequest, TaxCalculationResponse
from services.tax_service import calculate_taxes

router = APIRouter()


@router.post("", response_model=TaxCalculationResponse)
def tax_calculation(payload: TaxCalculationRequest) -> TaxCalculationResponse:
    """
    Calculate federal + state tax liability.

    Uses 2024 tax brackets. Returns effective rates, bracket breakdown,
    take-home pay, and personalized tax-saving tips.
    """
    try:
        return calculate_taxes(payload)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
