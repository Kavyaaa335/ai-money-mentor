"""
Personal Finance Calculator — India Edition
============================================
Deterministic formulas for:
  1. FIRE (Financial Independence, Retire Early)
  2. Emergency Fund
  3. Tax Regime Comparison (Old vs New — FY 2024-25)

No AI. No randomness. Pure math.
"""

from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

INFLATION_RATE = 0.06          # 6% annual inflation (India average)
POST_RETIRE_RETURN = 0.08      # 8% conservative post-retirement portfolio return
SIP_RETURN = 0.12              # 12% expected annual return on equity SIP
SAFE_WITHDRAWAL_RATE = 0.04    # 4% SWR (25x rule)
RETIREMENT_AGE = 60            # Default retirement age
LIFE_EXPECTANCY = 85           # Plan until 85


# ---------------------------------------------------------------------------
# 1. FIRE Calculator
# ---------------------------------------------------------------------------

@dataclass
class FIREResult:
    corpus_needed_today: float          # Corpus in today's rupees (25x rule)
    corpus_inflation_adjusted: float    # Corpus needed at retirement (inflation-adjusted)
    monthly_sip_required: float         # SIP needed to reach corpus
    years_to_retirement: int
    annual_expenses_today: float
    annual_expenses_at_retirement: float
    projected_savings_at_retirement: float
    fire_achievable_with_current_savings: bool
    shortfall: float                    # 0 if achievable, else gap amount


def calculate_fire(
    age: int,
    annual_income: float,
    annual_expenses: float,
    current_savings: float,
    retirement_age: int = RETIREMENT_AGE,
    inflation_rate: float = INFLATION_RATE,
    sip_return: float = SIP_RETURN,
    safe_withdrawal_rate: float = SAFE_WITHDRAWAL_RATE,
) -> FIREResult:
    """
    Calculate FIRE corpus and monthly SIP required.

    Args:
        age:                  Current age (years)
        annual_income:        Gross annual income (₹)
        annual_expenses:      Current annual expenses (₹)
        current_savings:      Existing investable corpus (₹)
        retirement_age:       Target retirement age (default 60)
        inflation_rate:       Expected annual inflation (default 6%)
        sip_return:           Expected annual SIP/investment return (default 12%)
        safe_withdrawal_rate: SWR for corpus sizing (default 4%)

    Returns:
        FIREResult dataclass with all computed values.

    Formulas:
        Corpus (today's ₹)     = Annual Expenses / SWR
        Inflation-adj corpus   = Corpus × (1 + inflation)^years
        SIP future value       = P × [((1+r)^n - 1) / r] × (1+r)
          where r = monthly rate, n = months
        Monthly SIP            = solve above for P given target FV
    """
    if retirement_age <= age:
        raise ValueError("retirement_age must be greater than current age.")
    if annual_expenses <= 0 or annual_income <= 0:
        raise ValueError("Income and expenses must be positive.")

    years = retirement_age - age
    months = years * 12

    # Step 1: Corpus needed in today's rupees (25x rule)
    corpus_today = annual_expenses / safe_withdrawal_rate

    # Step 2: Inflation-adjust to retirement date
    corpus_at_retirement = corpus_today * ((1 + inflation_rate) ** years)

    # Step 3: Annual expenses at retirement (inflation-adjusted)
    annual_expenses_at_retirement = annual_expenses * ((1 + inflation_rate) ** years)

    # Step 4: Grow existing savings to retirement date
    monthly_sip_rate = sip_return / 12
    projected_savings = current_savings * ((1 + sip_return) ** years)

    # Step 5: Gap to fill via SIP
    remaining_corpus = max(0.0, corpus_at_retirement - projected_savings)

    # Step 6: Monthly SIP via Future Value of Annuity formula
    #   FV = P × [((1+r)^n − 1) / r] × (1+r)
    #   P  = FV / ([((1+r)^n − 1) / r] × (1+r))
    if months > 0 and monthly_sip_rate > 0:
        fv_factor = (((1 + monthly_sip_rate) ** months - 1) / monthly_sip_rate) * (1 + monthly_sip_rate)
        monthly_sip = remaining_corpus / fv_factor
    else:
        monthly_sip = 0.0

    shortfall = max(0.0, corpus_at_retirement - projected_savings)
    achievable = projected_savings >= corpus_at_retirement

    return FIREResult(
        corpus_needed_today=round(corpus_today, 2),
        corpus_inflation_adjusted=round(corpus_at_retirement, 2),
        monthly_sip_required=round(monthly_sip, 2),
        years_to_retirement=years,
        annual_expenses_today=round(annual_expenses, 2),
        annual_expenses_at_retirement=round(annual_expenses_at_retirement, 2),
        projected_savings_at_retirement=round(projected_savings, 2),
        fire_achievable_with_current_savings=achievable,
        shortfall=round(shortfall, 2),
    )


# ---------------------------------------------------------------------------
# 2. Emergency Fund Calculator
# ---------------------------------------------------------------------------

@dataclass
class EmergencyFundResult:
    monthly_expenses: float
    recommended_months: int
    emergency_fund_needed: float
    current_fund: float
    gap: float                  # 0 if already funded
    is_funded: bool
    monthly_sip_to_build: float  # SIP to build fund in `build_in_months`


def calculate_emergency_fund(
    monthly_expenses: float,
    current_emergency_fund: float = 0.0,
    months_cover: int = 6,
    build_in_months: int = 12,
    liquid_return: float = 0.07,  # Liquid fund / FD return
) -> EmergencyFundResult:
    """
    Calculate emergency fund requirement and gap.

    Args:
        monthly_expenses:       Total monthly outflows (₹)
        current_emergency_fund: Already-saved liquid amount (₹)
        months_cover:           Months of expenses to cover (default 6)
        build_in_months:        Months in which to build the fund (default 12)
        liquid_return:          Annual return on liquid savings (default 7%)

    Returns:
        EmergencyFundResult dataclass.

    Formula:
        Emergency Fund = monthly_expenses × months_cover
        Gap            = max(0, Emergency Fund − current_fund)
        Monthly SIP    = Gap / [((1+r)^n − 1) / r × (1+r)]
    """
    if monthly_expenses <= 0:
        raise ValueError("monthly_expenses must be positive.")

    target = monthly_expenses * months_cover
    gap = max(0.0, target - current_emergency_fund)
    is_funded = gap == 0.0

    # SIP to build the gap in `build_in_months`
    r = liquid_return / 12
    if gap > 0 and build_in_months > 0 and r > 0:
        fv_factor = (((1 + r) ** build_in_months - 1) / r) * (1 + r)
        monthly_sip = gap / fv_factor
    else:
        monthly_sip = 0.0

    return EmergencyFundResult(
        monthly_expenses=round(monthly_expenses, 2),
        recommended_months=months_cover,
        emergency_fund_needed=round(target, 2),
        current_fund=round(current_emergency_fund, 2),
        gap=round(gap, 2),
        is_funded=is_funded,
        monthly_sip_to_build=round(monthly_sip, 2),
    )


# ---------------------------------------------------------------------------
# 3. India Tax Regime Comparison — FY 2024-25
# ---------------------------------------------------------------------------

@dataclass
class TaxRegimeResult:
    gross_income: float
    # Old Regime
    old_taxable_income: float
    old_total_deductions: float
    old_tax_before_cess: float
    old_cess: float
    old_total_tax: float
    old_in_hand_annual: float
    # New Regime
    new_taxable_income: float
    new_total_deductions: float
    new_tax_before_cess: float
    new_cess: float
    new_total_tax: float
    new_in_hand_annual: float
    # Verdict
    better_regime: str
    annual_saving: float


def _apply_surcharge(tax: float, income: float) -> float:
    """Apply surcharge on income tax for high earners (same for both regimes)."""
    if income > 5_00_00_000:
        return tax * 1.37
    elif income > 2_00_00_000:
        return tax * 1.25
    elif income > 1_00_00_000:
        return tax * 1.15
    elif income > 50_00_000:
        return tax * 1.10
    return tax


def _old_regime_tax(taxable_income: float) -> float:
    """
    FY 2024-25 Old Regime slabs:
      Up to ₹2.5L   → 0%
      ₹2.5L–₹5L     → 5%
      ₹5L–₹10L      → 20%
      Above ₹10L    → 30%
    """
    tax = 0.0
    slabs = [
        (2_50_000,  0.00),
        (5_00_000,  0.05),
        (10_00_000, 0.20),
        (float("inf"), 0.30),
    ]
    prev = 0
    for ceiling, rate in slabs:
        if taxable_income <= prev:
            break
        taxable_in_slab = min(taxable_income, ceiling) - prev
        tax += taxable_in_slab * rate
        prev = ceiling

    # Rebate u/s 87A: full rebate if taxable income ≤ ₹5L
    if taxable_income <= 5_00_000:
        tax = 0.0

    return tax


def _new_regime_tax(taxable_income: float) -> float:
    """
    FY 2024-25 New Regime slabs (post-Budget 2024):
      Up to ₹3L      → 0%
      ₹3L–₹7L        → 5%
      ₹7L–₹10L       → 10%
      ₹10L–₹12L      → 15%
      ₹12L–₹15L      → 20%
      Above ₹15L     → 30%
    """
    tax = 0.0
    slabs = [
        (3_00_000,   0.00),
        (7_00_000,   0.05),
        (10_00_000,  0.10),
        (12_00_000,  0.15),
        (15_00_000,  0.20),
        (float("inf"), 0.30),
    ]
    prev = 0
    for ceiling, rate in slabs:
        if taxable_income <= prev:
            break
        taxable_in_slab = min(taxable_income, ceiling) - prev
        tax += taxable_in_slab * rate
        prev = ceiling

    # Rebate u/s 87A: full rebate if taxable income ≤ ₹7L
    if taxable_income <= 7_00_000:
        tax = 0.0

    return tax


def compare_tax_regimes(
    gross_income: float,
    # Old regime deductions
    section_80c: float = 0.0,          # Max ₹1.5L (PPF, ELSS, LIC, etc.)
    section_80d: float = 0.0,          # Health insurance premium
    hra_exemption: float = 0.0,        # HRA exempt portion
    lta_exemption: float = 0.0,        # Leave Travel Allowance
    home_loan_interest: float = 0.0,   # Section 24(b), max ₹2L for self-occupied
    nps_80ccd1b: float = 0.0,          # Additional NPS, max ₹50k
    other_deductions: float = 0.0,     # 80E, 80G, etc.
) -> TaxRegimeResult:
    """
    Compare Old vs New income tax regime for FY 2024-25.

    Args:
        gross_income:       Gross annual salary / income (₹)
        section_80c:        80C investments — capped at ₹1,50,000
        section_80d:        Medical insurance premiums
        hra_exemption:      HRA exemption already calculated
        lta_exemption:      LTA exemption
        home_loan_interest: Interest on home loan (self-occupied cap: ₹2,00,000)
        nps_80ccd1b:        NPS contribution over 80C, capped at ₹50,000
        other_deductions:   Other eligible deductions

    Returns:
        TaxRegimeResult with full breakdown and better regime recommendation.
    """
    if gross_income <= 0:
        raise ValueError("gross_income must be positive.")

    STANDARD_DEDUCTION_OLD = 50_000
    STANDARD_DEDUCTION_NEW = 75_000   # Increased in Budget 2024
    CESS_RATE = 0.04

    # --- Old Regime ---
    capped_80c = min(section_80c, 1_50_000)
    capped_hl  = min(home_loan_interest, 2_00_000)
    capped_nps = min(nps_80ccd1b, 50_000)

    old_deductions = (
        STANDARD_DEDUCTION_OLD
        + capped_80c
        + section_80d
        + hra_exemption
        + lta_exemption
        + capped_hl
        + capped_nps
        + other_deductions
    )
    old_taxable = max(0.0, gross_income - old_deductions)
    old_tax     = _old_regime_tax(old_taxable)
    old_tax     = _apply_surcharge(old_tax, old_taxable)
    old_cess    = old_tax * CESS_RATE
    old_total   = old_tax + old_cess

    # --- New Regime ---
    # Only standard deduction is allowed; NPS employer contribution (80CCD2) allowed
    # but excluded here as it depends on employer. All other deductions disallowed.
    new_deductions = STANDARD_DEDUCTION_NEW
    new_taxable = max(0.0, gross_income - new_deductions)
    new_tax     = _new_regime_tax(new_taxable)
    new_tax     = _apply_surcharge(new_tax, new_taxable)
    new_cess    = new_tax * CESS_RATE
    new_total   = new_tax + new_cess

    # --- Verdict ---
    if old_total < new_total:
        better_regime = "Old Regime"
        saving = new_total - old_total
    elif new_total < old_total:
        better_regime = "New Regime"
        saving = old_total - new_total
    else:
        better_regime = "Equal"
        saving = 0.0

    return TaxRegimeResult(
        gross_income=round(gross_income, 2),
        old_taxable_income=round(old_taxable, 2),
        old_total_deductions=round(old_deductions, 2),
        old_tax_before_cess=round(old_tax, 2),
        old_cess=round(old_cess, 2),
        old_total_tax=round(old_total, 2),
        old_in_hand_annual=round(gross_income - old_total, 2),
        new_taxable_income=round(new_taxable, 2),
        new_total_deductions=round(new_deductions, 2),
        new_tax_before_cess=round(new_tax, 2),
        new_cess=round(new_cess, 2),
        new_total_tax=round(new_total, 2),
        new_in_hand_annual=round(gross_income - new_total, 2),
        better_regime=better_regime,
        annual_saving=round(saving, 2),
    )


# ---------------------------------------------------------------------------
# Pretty-print helpers
# ---------------------------------------------------------------------------

def _fmt(n: float) -> str:
    """Format number as Indian rupee string with lakh/crore grouping."""
    return f"₹{n:>14,.2f}"


def print_fire_result(r: FIREResult) -> None:
    print("\n" + "=" * 52)
    print("  FIRE CALCULATOR RESULTS")
    print("=" * 52)
    print(f"  Years to retirement          : {r.years_to_retirement} yrs")
    print(f"  Annual expenses (today)      : {_fmt(r.annual_expenses_today)}")
    print(f"  Annual expenses (at retire.) : {_fmt(r.annual_expenses_at_retirement)}")
    print(f"  Corpus needed (today's ₹)   : {_fmt(r.corpus_needed_today)}")
    print(f"  Corpus needed (inflation-adj): {_fmt(r.corpus_inflation_adjusted)}")
    print(f"  Projected savings at retire. : {_fmt(r.projected_savings_at_retirement)}")
    print(f"  Monthly SIP required         : {_fmt(r.monthly_sip_required)}")
    print(f"  Shortfall                    : {_fmt(r.shortfall)}")
    status = "✅ YES" if r.fire_achievable_with_current_savings else "❌ NO — SIP needed"
    print(f"  FIRE with current savings?   : {status}")
    print("=" * 52)


def print_emergency_fund_result(r: EmergencyFundResult) -> None:
    print("\n" + "=" * 52)
    print("  EMERGENCY FUND RESULTS")
    print("=" * 52)
    print(f"  Monthly expenses             : {_fmt(r.monthly_expenses)}")
    print(f"  Months of cover              : {r.recommended_months} months")
    print(f"  Emergency fund needed        : {_fmt(r.emergency_fund_needed)}")
    print(f"  Current fund                 : {_fmt(r.current_fund)}")
    print(f"  Gap                          : {_fmt(r.gap)}")
    print(f"  Monthly SIP to build it      : {_fmt(r.monthly_sip_to_build)}")
    status = "✅ Fully funded" if r.is_funded else "❌ Not yet funded"
    print(f"  Status                       : {status}")
    print("=" * 52)


def print_tax_result(r: TaxRegimeResult) -> None:
    print("\n" + "=" * 52)
    print("  TAX REGIME COMPARISON — FY 2024-25")
    print("=" * 52)
    print(f"  Gross Income                 : {_fmt(r.gross_income)}")
    print()
    print(f"  {'':28s}  {'OLD':>10}  {'NEW':>10}")
    print(f"  {'-'*50}")
    print(f"  {'Total Deductions':<28s}  {_fmt(r.old_total_deductions):>10}  {_fmt(r.new_total_deductions):>10}")
    print(f"  {'Taxable Income':<28s}  {_fmt(r.old_taxable_income):>10}  {_fmt(r.new_taxable_income):>10}")
    print(f"  {'Tax (before cess)':<28s}  {_fmt(r.old_tax_before_cess):>10}  {_fmt(r.new_tax_before_cess):>10}")
    print(f"  {'Cess (4%)':<28s}  {_fmt(r.old_cess):>10}  {_fmt(r.new_cess):>10}")
    print(f"  {'Total Tax':<28s}  {_fmt(r.old_total_tax):>10}  {_fmt(r.new_total_tax):>10}")
    print(f"  {'Annual In-Hand':<28s}  {_fmt(r.old_in_hand_annual):>10}  {_fmt(r.new_in_hand_annual):>10}")
    print()
    print(f"  ✅ Better Regime  : {r.better_regime}")
    print(f"  💰 Annual Saving  : {_fmt(r.annual_saving)}")
    print("=" * 52)


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # 1. FIRE
    fire = calculate_fire(
        age=30,
        annual_income=18_00_000,
        annual_expenses=9_00_000,
        current_savings=15_00_000,
        retirement_age=50,
    )
    print_fire_result(fire)

    # 2. Emergency Fund
    ef = calculate_emergency_fund(
        monthly_expenses=75_000,
        current_emergency_fund=2_00_000,
        months_cover=6,
        build_in_months=12,
    )
    print_emergency_fund_result(ef)

    # 3. Tax Comparison
    tax = compare_tax_regimes(
        gross_income=18_00_000,
        section_80c=1_50_000,
        section_80d=25_000,
        hra_exemption=1_20_000,
        nps_80ccd1b=50_000,
    )
    print_tax_result(tax)
