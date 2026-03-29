# AI Money Mentor 🪙
### ET Money Hackathon — Problem Statement 9

> 95% of Indians don't have a financial plan. Financial advisors charge ₹25,000+/year and serve only HNIs. AI Money Mentor makes expert financial planning as accessible as checking WhatsApp.

---

## Live Demo

Open `frontend/ai_money_mentor.html` in any browser — no server, no install, instant demo.

---

## What It Does

| Module | Description |
|---|---|
| 💯 Money Health Score | 6-dimension financial wellness score: emergency fund, insurance, investments, debt, tax efficiency, retirement readiness |
| 🔥 FIRE Path Planner | Age, income, expenses → corpus needed, monthly SIP, inflation-adjusted target, year-by-year projection |
| 🧾 Tax Wizard | Old vs New regime comparison using real FY 2024-25 slabs. Finds every deduction gap. |
| 🛡️ Emergency Fund | 6-month cover target, gap analysis, SIP to build it via liquid funds |
| 🎯 Goal Planner | 7 life goals (home, education, wedding, FIRE...) → SIP per goal, fund recommendations |
| 💬 AI Mentor Chat | Contextual Q&A on SIPs, mutual funds, tax, insurance, bonuses |

---

## Architecture

```
ai-money-mentor/
├── frontend/
│   └── ai_money_mentor.html      # Complete SPA — all 6 modules, zero dependencies
│
├── backend/
│   ├── main.py                   # FastAPI app entry point
│   ├── requirements.txt
│   ├── india_finance_calculator.py  # Pure deterministic finance functions (testable)
│   ├── core/
│   │   └── config.py             # Pydantic settings
│   ├── models/
│   │   ├── onboarding.py         # Request/Response schemas
│   │   ├── fire_plan.py
│   │   └── tax_calculation.py
│   ├── routers/
│   │   ├── onboarding.py         # Thin route handlers
│   │   ├── fire_plan.py
│   │   └── tax_calculation.py
│   └── services/
│       ├── onboarding_service.py # Business logic
│       ├── fire_plan_service.py  # FIRE compound growth math
│       └── tax_service.py        # FY24-25 slab engine
│
└── docs/
    ├── api_requests.http          # Sample API calls (VS Code REST Client)
    └── ARCHITECTURE.md            # System design notes
```

---

## Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

Interactive API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## API Endpoints

### `POST /onboarding`
```json
{
  "name": "Priya Sharma",
  "age": 30,
  "annual_income": 1800000,
  "monthly_expenses": 75000,
  "current_savings": 1500000,
  "risk_tolerance": "moderate",
  "target_retirement_age": 50
}
```

### `POST /fire-plan`
```json
{
  "current_age": 30,
  "target_retirement_age": 50,
  "annual_expenses_in_retirement": 900000,
  "current_portfolio_value": 1500000,
  "monthly_contribution": 57740,
  "expected_annual_return_percent": 12.0,
  "withdrawal_strategy": "rule_of_25",
  "inflation_rate_percent": 6.0
}
```

### `POST /tax-calculation`
```json
{
  "gross_income": 1800000,
  "filing_status": "single",
  "pre_tax_deductions": 23000,
  "tax_year": 2024,
  "state": "CA"
}
```

---

## Key Formulas (All Deterministic — No AI for Math)

**FIRE Corpus** = Annual Expenses ÷ Safe Withdrawal Rate (4%)

**Inflation-adjusted corpus** = Corpus × (1 + 0.06)^years

**Monthly SIP** = FV ÷ [((1+r)^n − 1) / r × (1+r)]  where r = monthly return rate

**Old Regime Tax** = Slab rates on (Gross − 80C − 80D − HRA − NPS − 24b − Std. Ded.)

**New Regime Tax** = Slab rates on (Gross − ₹75,000 std. deduction) with 87A rebate up to ₹7L

---

## Running Tests

```bash
cd backend
python india_finance_calculator.py   # Runs all 3 calculators with sample output
python test_api.py                   # Unit tests for all finance functions
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Vanilla HTML/CSS/JS — zero dependencies, instant load |
| Backend | Python 3.11 + FastAPI + Pydantic v2 |
| Finance Engine | Pure deterministic Python — no ML, no AI for calculations |
| API Docs | FastAPI auto-generated Swagger UI |

---

## Team

Built for ET Money Hackathon — Phase 2 Sprint Submission.

---

## Roadmap (Post-Hackathon)

- [ ] Connect frontend to live FastAPI backend
- [ ] Add Claude API integration for richer AI chat responses
- [ ] CAMS statement upload + XIRR portfolio X-ray
- [ ] Couple's joint financial planner
- [ ] WhatsApp bot integration via Twilio
- [ ] Deploy on Vercel (frontend) + Railway (backend)
