from models.onboarding import OnboardingRequest, OnboardingResponse


def process_onboarding(req: OnboardingRequest) -> OnboardingResponse:
    years_to_retirement = req.target_retirement_age - req.age
    annual_savings = req.annual_income - (req.monthly_expenses * 12)
    monthly_savings = annual_savings / 12
    savings_rate = (annual_savings / req.annual_income) * 100 if req.annual_income > 0 else 0

    fire_score = _calculate_fire_readiness_score(
        savings_rate=savings_rate,
        years_to_retirement=years_to_retirement,
        current_savings=req.current_savings,
        annual_income=req.annual_income,
        risk_tolerance=req.risk_tolerance,
    )

    next_steps = _generate_next_steps(savings_rate, fire_score, req)

    return OnboardingResponse(
        message=f"Welcome, {req.name}! Your FIRE profile has been created.",
        profile_summary={
            "name": req.name,
            "age": req.age,
            "annual_income": req.annual_income,
            "monthly_expenses": req.monthly_expenses,
            "current_savings": req.current_savings,
            "risk_tolerance": req.risk_tolerance,
            "target_retirement_age": req.target_retirement_age,
        },
        years_to_retirement=years_to_retirement,
        monthly_savings_capacity=round(monthly_savings, 2),
        savings_rate_percent=round(savings_rate, 1),
        fire_readiness_score=fire_score,
        next_steps=next_steps,
    )


def _calculate_fire_readiness_score(
    savings_rate: float,
    years_to_retirement: int,
    current_savings: float,
    annual_income: float,
    risk_tolerance: str,
) -> int:
    score = 0

    # Savings rate (max 40 pts)
    if savings_rate >= 50:
        score += 40
    elif savings_rate >= 30:
        score += 30
    elif savings_rate >= 20:
        score += 20
    elif savings_rate >= 10:
        score += 10

    # Runway (max 30 pts)
    if years_to_retirement >= 20:
        score += 30
    elif years_to_retirement >= 15:
        score += 22
    elif years_to_retirement >= 10:
        score += 14
    else:
        score += 5

    # Current savings vs income ratio (max 20 pts)
    savings_ratio = current_savings / annual_income if annual_income > 0 else 0
    if savings_ratio >= 1.0:
        score += 20
    elif savings_ratio >= 0.5:
        score += 12
    elif savings_ratio >= 0.25:
        score += 6

    # Risk tolerance bonus (max 10 pts)
    bonus = {"aggressive": 10, "moderate": 6, "conservative": 3}
    score += bonus.get(risk_tolerance, 6)

    return min(score, 100)


def _generate_next_steps(
    savings_rate: float, fire_score: int, req: OnboardingRequest
) -> list[str]:
    steps = []

    if savings_rate < 20:
        steps.append("Increase your savings rate to at least 20% to accelerate FIRE progress.")
    if req.current_savings < req.annual_income * 0.5:
        steps.append("Build an emergency fund of 6 months of expenses before investing aggressively.")
    if fire_score < 50:
        steps.append("Consider reducing monthly expenses to widen your savings capacity.")
    steps.append("Max out tax-advantaged accounts (401k, IRA, HSA) before taxable investing.")
    steps.append("Run a FIRE Plan projection to see your exact target number.")
    if req.risk_tolerance == "conservative":
        steps.append("Review your asset allocation — a slightly higher equity exposure can significantly improve long-term returns.")

    return steps
