import httpx
from core.config import settings
from models.chat import ChatRequest, ChatResponse


def build_system_prompt(payload: ChatRequest) -> str:
    profile = payload.profile
    lines = [
        "You are ET Money's AI Money Mentor for Indian personal finance.",
        "Give practical, concise, personalised answers.",
        "Prefer Indian context: SIPs, mutual funds, emergency fund, insurance, tax regime, NPS, PPF, and FIRE planning.",
        "Do not claim to execute trades or guarantee returns.",
        "Use the user's profile as the primary context.",
        "",
        f"User name: {profile.name}",
        f"Age: {profile.age}",
        f"Annual income: ₹{profile.annual_income:,.0f}",
        f"Monthly expenses: ₹{profile.monthly_expenses:,.0f}",
        f"Current savings: ₹{profile.current_savings:,.0f}",
    ]

    if payload.context_summary:
        lines.extend(["", "Current planner context:", payload.context_summary])

    return "\n".join(lines)


async def generate_chat_reply(payload: ChatRequest) -> ChatResponse:
    api_key = settings.ANTHROPIC_API_KEY
    if not api_key:
        return _fallback_response(payload, "fallback-local")

    request_body = {
        "model": settings.ANTHROPIC_MODEL,
        "max_tokens": 500,
        "system": build_system_prompt(payload),
        "messages": [
            {"role": "user", "content": payload.message},
        ],
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json=request_body,
            )
            response.raise_for_status()
            data = response.json()

        parts = data.get("content", [])
        reply = " ".join(
            part.get("text", "").strip()
            for part in parts
            if part.get("type") == "text" and part.get("text")
        ).strip()

        if not reply:
            return _fallback_response(payload, "fallback-empty")

        return ChatResponse(
            reply=reply,
            provider=f"anthropic:{settings.ANTHROPIC_MODEL}",
            used_fallback=False,
        )
    except Exception:
        return _fallback_response(payload, "fallback-error")


def _fallback_response(payload: ChatRequest, provider: str) -> ChatResponse:
    profile = payload.profile
    monthly_surplus = max(0, (profile.annual_income / 12) - profile.monthly_expenses)
    emergency_target = profile.monthly_expenses * 6
    emergency_gap = max(0, emergency_target - profile.current_savings)

    reply = (
        f"Based on your profile, {profile.name}, you currently have an estimated monthly surplus of "
        f"₹{monthly_surplus:,.0f}. "
        f"Your 6-month emergency fund target is ₹{emergency_target:,.0f}, leaving a gap of "
        f"₹{emergency_gap:,.0f}. "
        "A sensible order of action is: "
        "1) build or protect your emergency fund, "
        "2) use tax-efficient options like EPF/PPF/NPS/ELSS as relevant, "
        "3) direct long-term surplus into diversified SIPs. "
        "If you add an Anthropic API key in the backend `.env`, this chat will use Claude for richer personalised replies."
    )

    return ChatResponse(reply=reply, provider=provider, used_fallback=True)
