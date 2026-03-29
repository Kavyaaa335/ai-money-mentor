from pydantic import BaseModel, Field
from enum import Enum


class WithdrawalStrategy(str, Enum):
    rule_of_25 = "rule_of_25"       # 4% SWR
    rule_of_30 = "rule_of_30"       # 3.33% SWR (conservative)
    rule_of_33 = "rule_of_33"       # 3% SWR (very conservative)


class FirePlanRequest(BaseModel):
    current_age: int = Field(..., ge=18, le=80, examples=[32])
    target_retirement_age: int = Field(..., ge=25, le=85, examples=[50])
    annual_expenses_in_retirement: float = Field(..., gt=0, examples=[48000])
    current_portfolio_value: float = Field(..., ge=0, examples=[75000])
    monthly_contribution: float = Field(..., ge=0, examples=[2500])
    expected_annual_return_percent: float = Field(default=7.0, ge=1.0, le=20.0)
    withdrawal_strategy: WithdrawalStrategy = Field(default=WithdrawalStrategy.rule_of_25)
    inflation_rate_percent: float = Field(default=3.0, ge=0.0, le=10.0)


class YearlyProjection(BaseModel):
    year: int
    age: int
    portfolio_value: float
    annual_contribution: float


class FirePlanResponse(BaseModel):
    fire_number: float
    projected_portfolio_at_retirement: float
    fire_achievable: bool
    shortfall_or_surplus: float
    years_to_fire: int
    safe_withdrawal_rate_percent: float
    monthly_income_in_retirement: float
    inflation_adjusted_fire_number: float
    yearly_projections: list[YearlyProjection]
    recommendations: list[str]
