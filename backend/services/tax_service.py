from models.tax_calculation import (
    TaxCalculationRequest,
    TaxCalculationResponse,
    TaxBracketBreakdown,
    FilingStatus,
)

# 2024 Federal Income Tax Brackets
_BRACKETS_2024: dict[FilingStatus, list[tuple[float, float]]] = {
    FilingStatus.single: [
        (0.10, 11_600),
        (0.12, 47_150),
        (0.22, 100_525),
        (0.24, 191_950),
        (0.32, 243_725),
        (0.35, 609_350),
        (0.37, float("inf")),
    ],
    FilingStatus.married_filing_jointly: [
        (0.10, 23_200),
        (0.12, 94_300),
        (0.22, 201_050),
        (0.24, 383_900),
        (0.32, 487_450),
        (0.35, 731_200),
        (0.37, float("inf")),
    ],
    FilingStatus.married_filing_separately: [
        (0.10, 11_600),
        (0.12, 47_150),
        (0.22, 100_525),
        (0.24, 191_950),
        (0.32, 243_725),
        (0.35, 365_600),
        (0.37, float("inf")),
    ],
    FilingStatus.head_of_household: [
        (0.10, 16_550),
        (0.12, 63_100),
        (0.22, 100_500),
        (0.24, 191_950),
        (0.32, 243_700),
        (0.35, 609_350),
        (0.37, float("inf")),
    ],
}

_STANDARD_DEDUCTIONS_2024: dict[FilingStatus, float] = {
    FilingStatus.single: 14_600,
    FilingStatus.married_filing_jointly: 29_200,
    FilingStatus.married_filing_separately: 14_600,
    FilingStatus.head_of_household: 21_900,
}

# LTCG thresholds 2024 (single)
_LTCG_BRACKETS_SINGLE = [(0.0, 47_025), (0.15, 518_900), (0.20, float("inf"))]

# Estimated state income tax rates (simplified flat approximation)
_STATE_TAX_RATES: dict[str, float] = {
    "CA": 0.093, "NY": 0.0685, "TX": 0.0, "FL": 0.0, "WA": 0.0,
    "OR": 0.099, "MN": 0.0985, "NJ": 0.0637, "IL": 0.0495,
    "MA": 0.05, "GA": 0.055, "AZ": 0.025, "CO": 0.044,
    "NC": 0.0499, "VA": 0.0575, "OH": 0.04, "PA": 0.0307,
}


def calculate_taxes(req: TaxCalculationRequest) -> TaxCalculationResponse:
    # Step 1: AGI
    agi = req.gross_income - req.pre_tax_deductions

    # Step 2: Deduction
    standard = _STANDARD_DEDUCTIONS_2024.get(req.filing_status, 14_600)
    use_itemized = req.itemized_deductions > standard
    deduction_amount = req.itemized_deductions if use_itemized else standard
    deduction_label = "itemized" if use_itemized else "standard"

    # Step 3: Taxable income
    taxable_income = max(0.0, agi - deduction_amount)

    # Step 4: Federal income tax
    brackets = _BRACKETS_2024[req.filing_status]
    federal_tax, bracket_breakdown, marginal_rate = _apply_brackets(taxable_income, brackets)

    # Step 5: FICA (on gross wages, not AGI)
    fica = _calculate_fica(req.gross_income)

    # Step 6: State tax (simplified)
    state_rate = _STATE_TAX_RATES.get(req.state.upper(), 0.05)
    state_tax = agi * state_rate

    # Step 7: LTCG tax
    ltcg_tax = _calculate_ltcg_tax(req.long_term_capital_gains, taxable_income)

    total_tax = federal_tax + fica + state_tax + ltcg_tax
    total_income = req.gross_income + req.long_term_capital_gains + req.qualified_dividends
    take_home = total_income - total_tax

    tips = _generate_tax_tips(req, agi, federal_tax, taxable_income)

    return TaxCalculationResponse(
        gross_income=round(req.gross_income, 2),
        adjusted_gross_income=round(agi, 2),
        taxable_income=round(taxable_income, 2),
        deduction_used=deduction_label,
        deduction_amount=round(deduction_amount, 2),
        federal_tax=round(federal_tax, 2),
        effective_federal_rate_percent=round((federal_tax / req.gross_income) * 100, 2) if req.gross_income else 0,
        marginal_rate_percent=round(marginal_rate * 100, 1),
        fica_tax=round(fica, 2),
        estimated_state_tax=round(state_tax, 2),
        long_term_capital_gains_tax=round(ltcg_tax, 2),
        total_tax_burden=round(total_tax, 2),
        effective_total_rate_percent=round((total_tax / total_income) * 100, 2) if total_income else 0,
        take_home_annual=round(take_home, 2),
        take_home_monthly=round(take_home / 12, 2),
        bracket_breakdown=bracket_breakdown,
        tax_saving_tips=tips,
    )


def _apply_brackets(
    taxable_income: float,
    brackets: list[tuple[float, float]],
) -> tuple[float, list[TaxBracketBreakdown], float]:
    total_tax = 0.0
    prev_limit = 0.0
    breakdown = []
    marginal_rate = brackets[0][0]

    for rate, upper_limit in brackets:
        if taxable_income <= prev_limit:
            break
        income_in_bracket = min(taxable_income, upper_limit) - prev_limit
        tax_in_bracket = income_in_bracket * rate
        total_tax += tax_in_bracket
        marginal_rate = rate
        breakdown.append(TaxBracketBreakdown(
            rate_percent=round(rate * 100, 1),
            taxable_income_in_bracket=round(income_in_bracket, 2),
            tax_owed=round(tax_in_bracket, 2),
        ))
        prev_limit = upper_limit

    return total_tax, breakdown, marginal_rate


def _calculate_fica(gross_income: float) -> float:
    ss_wage_base = 168_600  # 2024
    ss_tax = min(gross_income, ss_wage_base) * 0.062
    medicare_tax = gross_income * 0.0145
    # Additional Medicare tax for high earners
    additional_medicare = max(0, gross_income - 200_000) * 0.009
    return ss_tax + medicare_tax + additional_medicare


def _calculate_ltcg_tax(ltcg: float, taxable_income: float) -> float:
    if ltcg <= 0:
        return 0.0
    # Simplified: stack LTCG on top of ordinary income
    combined = taxable_income + ltcg
    for rate, threshold in _LTCG_BRACKETS_SINGLE:
        if combined <= threshold:
            return ltcg * rate
    return ltcg * 0.20


def _generate_tax_tips(
    req: TaxCalculationRequest,
    agi: float,
    federal_tax: float,
    taxable_income: float,
) -> list[str]:
    tips = []

    if req.pre_tax_deductions < 23_000:
        room = 23_000 - req.pre_tax_deductions
        tips.append(f"You can contribute up to ${room:,.0f} more to a 401(k) to reduce your AGI.")

    if agi < 161_000:  # 2024 Roth IRA phaseout (single)
        tips.append("You're eligible for a Roth IRA — consider contributing up to $7,000 ($8,000 if 50+) for tax-free growth.")

    if req.long_term_capital_gains == 0 and taxable_income < 100_000:
        tips.append("Consider tax-loss harvesting in your taxable accounts to offset future gains.")

    if req.state in ("CA", "NY", "NJ", "OR", "MN"):
        tips.append(f"Your state ({req.state}) has high income taxes. Maxing pre-tax accounts also reduces your state tax burden.")

    if federal_tax > 0 and req.itemized_deductions == 0:
        tips.append("Track charitable contributions, mortgage interest, and property taxes — you may benefit from itemizing.")

    tips.append("Contribute to an HSA (up to $4,150 single / $8,300 family in 2024) for a triple tax advantage.")
    return tips
