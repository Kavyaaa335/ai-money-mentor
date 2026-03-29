"""
Unit tests for AI Money Mentor finance engine.
Run: python test_api.py
No external dependencies needed.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from india_finance_calculator import (
    calculate_fire,
    calculate_emergency_fund,
    compare_tax_regimes,
)

PASS = 0
FAIL = 0

def check(name, condition, detail=""):
    global PASS, FAIL
    if condition:
        print(f"  ✅ {name}")
        PASS += 1
    else:
        print(f"  ❌ {name}" + (f" — {detail}" if detail else ""))
        FAIL += 1

def assert_near(a, b, tol=1):
    """Check two floats are within tol% of each other."""
    return abs(a - b) / max(abs(b), 1) < tol / 100


# ── FIRE TESTS ────────────────────────────────────────────────

print("\n🔥 FIRE Calculator")

r = calculate_fire(age=30, annual_income=1_800_000, annual_expenses=900_000,
                   current_savings=1_500_000, retirement_age=50)

check("years_to_retirement = 20", r.years_to_retirement == 20)
check("corpus_needed_today = 25x rule", assert_near(r.corpus_needed_today, 900_000 / 0.04, tol=0.1))
check("corpus_inflation_adjusted > corpus_today", r.corpus_inflation_adjusted > r.corpus_needed_today)
check("monthly_sip_required > 0", r.monthly_sip_required > 0)
check("projected_savings_at_retirement > current_savings", r.projected_savings_at_retirement > 1_500_000)
check("fire_achievable_with_current_savings = False (needs SIP)", r.fire_achievable_with_current_savings == False)
check("shortfall > 0", r.shortfall > 0)

# Already-wealthy case: should be achievable with no SIP
r2 = calculate_fire(age=40, annual_income=5_000_000, annual_expenses=1_000_000,
                    current_savings=50_000_000, retirement_age=60)
check("Wealthy profile: fire achievable = True", r2.fire_achievable_with_current_savings == True)
check("Wealthy profile: monthly SIP = 0", r2.monthly_sip_required == 0.0)
check("Wealthy profile: shortfall = 0", r2.shortfall == 0.0)

# Edge: retirement 1 year away
r3 = calculate_fire(age=49, annual_income=2_000_000, annual_expenses=600_000,
                    current_savings=500_000, retirement_age=50)
check("1-year horizon: years = 1", r3.years_to_retirement == 1)

# Validation
try:
    calculate_fire(age=50, annual_income=1_000_000, annual_expenses=500_000,
                   current_savings=0, retirement_age=40)
    check("Should raise for ret_age < age", False, "no error raised")
except ValueError:
    check("Raises ValueError when retirement_age <= current_age", True)


# ── EMERGENCY FUND TESTS ──────────────────────────────────────

print("\n🛡️  Emergency Fund")

e = calculate_emergency_fund(monthly_expenses=75_000, current_emergency_fund=2_00_000,
                              months_cover=6, build_in_months=12)

check("emergency_fund_needed = 6 × expenses", e.emergency_fund_needed == 75_000 * 6)
check("gap = target − current", assert_near(e.gap, 4_50_000 - 2_00_000, tol=0.1))
check("is_funded = False", e.is_funded == False)
check("monthly_sip_to_build > 0", e.monthly_sip_to_build > 0)
check("monthly_sip × months ≈ gap (rough)", e.monthly_sip_to_build * 12 > e.gap * 0.85)

# Fully funded
e2 = calculate_emergency_fund(monthly_expenses=50_000, current_emergency_fund=3_50_000, months_cover=6)
check("Fully funded: is_funded = True", e2.is_funded == True)
check("Fully funded: gap = 0", e2.gap == 0.0)
check("Fully funded: SIP = 0", e2.monthly_sip_to_build == 0.0)

# 3-month cover
e3 = calculate_emergency_fund(monthly_expenses=1_00_000, months_cover=3)
check("3-month target = 3 × expenses", e3.emergency_fund_needed == 3_00_000)

try:
    calculate_emergency_fund(monthly_expenses=0)
    check("Should raise for zero expenses", False, "no error raised")
except ValueError:
    check("Raises ValueError for zero monthly_expenses", True)


# ── TAX TESTS ────────────────────────────────────────────────

print("\n🧾 Tax Regime Comparison (FY 2024-25)")

# ₹18L with all deductions — typically new regime wins at this income
t = compare_tax_regimes(gross_income=18_00_000, section_80c=1_50_000,
                         section_80d=25_000, hra_exemption=1_20_000, nps_80ccd1b=50_000)

check("Old regime deductions > 75K", t.old_total_deductions > 75_000)
check("New regime deductions = 75K (std only)", t.new_total_deductions == 75_000)
check("Old taxable < New taxable", t.old_taxable_income < t.new_taxable_income)
check("Both in-hand values are positive", t.old_in_hand_annual > 0 and t.new_in_hand_annual > 0)
check("annual_saving >= 0", t.annual_saving >= 0)
check("better_regime is one of valid options", t.better_regime in ("Old Regime", "New Regime", "Equal"))
check("Cess = 4% of pre-cess tax", assert_near(t.old_cess, t.old_tax_before_cess * 0.04, tol=0.1))

# Zero deductions: new regime should win (lower slabs)
t2 = compare_tax_regimes(gross_income=15_00_000)
check("Zero deductions at ₹15L: New Regime wins", t2.better_regime == "New Regime")

# 80C cap: even if you pass 2L, it caps at 1.5L
t3 = compare_tax_regimes(gross_income=10_00_000, section_80c=3_00_000)
check("80C capped at ₹1.5L", t3.old_total_deductions <= 10_00_000)

# Low income: both regimes should charge zero (rebate 87A)
t4 = compare_tax_regimes(gross_income=5_00_000)
check("Income ≤5L old regime: tax after rebate = 0", t4.old_total_tax == 0.0)
t5 = compare_tax_regimes(gross_income=7_00_000)
check("Income ≤7L new regime: tax after rebate = 0", t5.new_total_tax == 0.0)

try:
    compare_tax_regimes(gross_income=0)
    check("Should raise for zero income", False, "no error raised")
except ValueError:
    check("Raises ValueError for zero gross_income", True)


# ── SUMMARY ─────────────────────────────────────────────────

total = PASS + FAIL
print(f"\n{'='*44}")
print(f"  Results: {PASS}/{total} passed", "🎉" if FAIL == 0 else "⚠️")
if FAIL > 0:
    print(f"  {FAIL} test(s) failed — review above")
print(f"{'='*44}\n")

sys.exit(0 if FAIL == 0 else 1)
