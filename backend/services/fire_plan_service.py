from models.fire_plan import FirePlanRequest, FirePlanResponse, YearlyProjection, WithdrawalStrategy


_SWR_MAP = {
    WithdrawalStrategy.rule_of_25: 0.04,
    WithdrawalStrategy.rule_of_30: 1 / 30,
    WithdrawalStrategy.rule_of_33: 0.03,
}


def calculate_fire_plan(req: FirePlanRequest) -> FirePlanResponse:
    swr = _SWR_MAP[req.withdrawal_strategy]
    years = req.target_retirement_age - req.current_age
    monthly_rate = (req.expected_annual_return_percent / 100) / 12

    # FIRE number (today's dollars)
    fire_number = req.annual_expenses_in_retirement / swr

    # Inflation-adjusted FIRE number
    inflation_adjusted_fire = fire_number * (
        (1 + req.inflation_rate_percent / 100) ** years
    )

    # Project portfolio year-by-year
    projections, projected_value = _project_portfolio(
        current_value=req.current_portfolio_value,
        monthly_contribution=req.monthly_contribution,
        annual_return=req.expected_annual_return_percent / 100,
        years=years,
        start_age=req.current_age,
    )

    achievable = projected_value >= inflation_adjusted_fire
    shortfall_or_surplus = projected_value - inflation_adjusted_fire

    recommendations = _build_recommendations(
        achievable=achievable,
        shortfall=shortfall_or_surplus,
        swr=swr,
        years=years,
        req=req,
    )

    return FirePlanResponse(
        fire_number=round(fire_number, 2),
        projected_portfolio_at_retirement=round(projected_value, 2),
        fire_achievable=achievable,
        shortfall_or_surplus=round(shortfall_or_surplus, 2),
        years_to_fire=years,
        safe_withdrawal_rate_percent=round(swr * 100, 2),
        monthly_income_in_retirement=round((projected_value * swr) / 12, 2),
        inflation_adjusted_fire_number=round(inflation_adjusted_fire, 2),
        yearly_projections=projections,
        recommendations=recommendations,
    )


def _project_portfolio(
    current_value: float,
    monthly_contribution: float,
    annual_return: float,
    years: int,
    start_age: int,
) -> tuple[list[YearlyProjection], float]:
    monthly_rate = annual_return / 12
    portfolio = current_value
    projections = []

    for year in range(1, years + 1):
        annual_contribution = monthly_contribution * 12
        # Compound monthly within year
        for _ in range(12):
            portfolio = portfolio * (1 + monthly_rate) + monthly_contribution

        projections.append(YearlyProjection(
            year=year,
            age=start_age + year,
            portfolio_value=round(portfolio, 2),
            annual_contribution=round(annual_contribution, 2),
        ))

    return projections, portfolio


def _build_recommendations(
    achievable: bool,
    shortfall: float,
    swr: float,
    years: int,
    req: FirePlanRequest,
) -> list[str]:
    recs = []

    if not achievable:
        recs.append(
            f"You're projected to be ${abs(shortfall):,.0f} short of your FIRE number. "
            "Consider increasing monthly contributions or reducing retirement expenses."
        )
        extra_needed = abs(shortfall) / (years * 12)
        recs.append(f"Adding ~${extra_needed:,.0f}/month to contributions could close the gap.")

    if req.expected_annual_return_percent < 6:
        recs.append("A diversified index fund portfolio historically returns 7–10% annually — consider reviewing your asset allocation.")

    if req.monthly_contribution < 1000:
        recs.append("Increasing contributions now has an outsized effect due to compound growth over your timeline.")

    if years > 25 and achievable:
        recs.append("You're well on track! Consider a Coast FIRE strategy — you may be able to reduce contributions soon.")

    if swr == 0.04:
        recs.append("The 4% rule is widely used but consider a 3.5% rate for added safety in early retirement.")

    recs.append("Revisit this plan annually as income, expenses, and market conditions change.")
    return recs
