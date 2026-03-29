from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import onboarding, fire_plan, tax_calculation, chat
from core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="FIRE Planning API — onboarding, retirement projections, and tax calculations.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(onboarding.router, prefix="/onboarding", tags=["Onboarding"])
app.include_router(fire_plan.router, prefix="/fire-plan", tags=["FIRE Plan"])
app.include_router(tax_calculation.router, prefix="/tax-calculation", tags=["Tax"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.VERSION}
