from pydantic import BaseModel, Field, field_validator
from enum import Enum


class RiskTolerance(str, Enum):
    conservative = "conservative"
    moderate = "moderate"
    aggressive = "aggressive"


class OnboardingRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, examples=["Jane Doe"])
    age: int = Field(..., ge=18, le=100, examples=[30])
    annual_income: float = Field(..., gt=0, examples=[85000])
    monthly_expenses: float = Field(..., gt=0, examples=[3500])
    current_savings: float = Field(..., ge=0, examples=[40000])
    risk_tolerance: RiskTolerance = Field(default=RiskTolerance.moderate)
    target_retirement_age: int = Field(..., ge=30, le=80, examples=[50])

    @field_validator("target_retirement_age")
    @classmethod
    def retirement_after_current_age(cls, v, info):
        if "age" in info.data and v <= info.data["age"]:
            raise ValueError("target_retirement_age must be greater than current age")
        return v


class OnboardingResponse(BaseModel):
    message: str
    profile_summary: dict
    years_to_retirement: int
    monthly_savings_capacity: float
    savings_rate_percent: float
    fire_readiness_score: int  # 0–100
    next_steps: list[str]
