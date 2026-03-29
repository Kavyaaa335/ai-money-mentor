from pydantic import BaseModel, Field


class ChatProfile(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., ge=18, le=100)
    annual_income: float = Field(..., ge=0)
    monthly_expenses: float = Field(..., ge=0)
    current_savings: float = Field(..., ge=0)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    profile: ChatProfile
    context_summary: str | None = Field(
        default=None,
        description="Optional summary of planner outputs currently visible in the frontend.",
    )


class ChatResponse(BaseModel):
    reply: str
    provider: str
    used_fallback: bool = False
