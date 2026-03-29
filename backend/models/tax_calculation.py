from pydantic import BaseModel, Field
from enum import Enum


class FilingStatus(str, Enum):
    single = "single"
    married_filing_jointly = "married_filing_jointly"
    married_filing_separately = "married_filing_separately"
    head_of_household = "head_of_household"


class TaxCalculationRequest(BaseModel):
    gross_income: float = Field(..., gt=0, examples=[120000])
    filing_status: FilingStatus = Field(default=FilingStatus.single)
    pre_tax_deductions: float = Field(default=0.0, ge=0, examples=[23000],
        description="401k, HSA, FSA contributions etc.")
    itemized_deductions: float = Field(default=0.0, ge=0, examples=[0],
        description="If 0, standard deduction is used automatically")
    tax_year: int = Field(default=2024, ge=2020, le=2030)
    state: str = Field(default="CA", min_length=2, max_length=2, examples=["CA"])
    long_term_capital_gains: float = Field(default=0.0, ge=0, examples=[5000])
    qualified_dividends: float = Field(default=0.0, ge=0)


class TaxBracketBreakdown(BaseModel):
    rate_percent: float
    taxable_income_in_bracket: float
    tax_owed: float


class TaxCalculationResponse(BaseModel):
    gross_income: float
    adjusted_gross_income: float
    taxable_income: float
    deduction_used: str          # "standard" or "itemized"
    deduction_amount: float
    federal_tax: float
    effective_federal_rate_percent: float
    marginal_rate_percent: float
    fica_tax: float              # Social Security + Medicare
    estimated_state_tax: float
    long_term_capital_gains_tax: float
    total_tax_burden: float
    effective_total_rate_percent: float
    take_home_annual: float
    take_home_monthly: float
    bracket_breakdown: list[TaxBracketBreakdown]
    tax_saving_tips: list[str]
