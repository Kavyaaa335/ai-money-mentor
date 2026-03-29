# Architecture — AI Money Mentor

## System Design

```
Browser (User)
     │
     ▼
┌─────────────────────────────────┐
│   Frontend (ai_money_mentor.html)│
│   - 6 interactive modules        │
│   - Live slider calculations     │
│   - AI Mentor Chat (rule-based)  │
│   - Zero dependencies, runs offline│
└──────────────┬──────────────────┘
               │ HTTP (Phase 2)
               ▼
┌─────────────────────────────────┐
│   FastAPI Backend               │
│   POST /onboarding              │
│   POST /fire-plan               │
│   POST /tax-calculation         │
│                                 │
│   ┌──────────────────────────┐  │
│   │ Services Layer           │  │
│   │ onboarding_service.py    │  │
│   │ fire_plan_service.py     │  │
│   │ tax_service.py           │  │
│   └──────────────────────────┘  │
│   ┌──────────────────────────┐  │
│   │ Finance Engine           │  │
│   │ india_finance_calculator │  │
│   │ Pure deterministic math  │  │
│   └──────────────────────────┘  │
└─────────────────────────────────┘
```

## Key Design Decisions

**Why pure deterministic math, not ML?**
Financial calculations must be auditable and explainable. FIRE corpus, SIP amounts, and tax liability have exact formulas — using ML here would introduce error and make the system untrustworthy for users making real money decisions.

**Why a single HTML file for the frontend?**
For the hackathon prototype: zero-friction demo. Judges open one file, everything works. For production, this splits into a proper React/Next.js app calling the FastAPI backend.

**Why FastAPI?**
- Auto-generates Swagger docs (http://localhost:8000/docs)
- Pydantic v2 gives free input validation with readable error messages
- Async-ready for adding Claude API calls in Phase 2
- Type-safe end to end

## Finance Formulas

### FIRE Corpus (25x Rule)
```
Corpus_today = Annual_Expenses / SWR
Corpus_adj   = Corpus_today × (1 + inflation)^years
```

### Monthly SIP (Future Value of Annuity)
```
FV = P × [((1+r)^n − 1) / r] × (1+r)
P  = FV / [((1+r)^n − 1) / r × (1+r)]

where r = monthly_return = annual_return / 12
      n = months_to_retirement
```

### India Tax FY 2024-25
```
Old Regime: Standard deduction ₹50K + 80C (cap ₹1.5L) + 80D + HRA + NPS (cap ₹50K) + 24(b) (cap ₹2L)
New Regime: Standard deduction ₹75K only. 87A rebate up to ₹7L taxable income.
Both: 4% Health & Education Cess on tax amount.
```

## Phase 2 Roadmap

1. Wire frontend `fetch()` calls to FastAPI endpoints
2. Add Claude API in backend for richer AI chat (system prompt = user's financial profile)
3. Add CAMS PDF upload + XIRR calculation endpoint
4. Add user auth (JWT) + PostgreSQL for profile persistence
5. Deploy: Vercel (frontend) + Railway or Render (backend)
