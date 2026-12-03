from app.services.llm_service import ask_llm
from app.services.status_service import build_status

LIVE_KEYWORDS = [
    "right now", "currently", "current", "today", "happening",
    "dangerous", "is there", "latest", "now",
]


def classify_intent(question: str) -> str:
    """Rules decide: does this question need live data?"""
    q = question.lower()
    if any(word in q for word in LIVE_KEYWORDS):
        return "live_status"
    return "explainer"


def format_context(s: dict) -> str:
    return (
        f"Kp index: {s['kp_index']} (measured at {s['kp_time']})\n"
        f"NOAA G-scale: {s['g_scale']} ({s['storm_label']})\n"
        f"Storm happening: {s['storm_happening']}\n"
        f"Strongest flare in last 6 hours: {s['peak_flare_6h']} at {s['peak_flare_time']}\n"
        f"Current flare level: {s['current_flare_level']}\n"
        f"Danger level (rule-based): {s['danger_level']}"
    )


def answer_question(question: str) -> dict:
    intent = classify_intent(question)

    status = None
    context = None
    if intent == "live_status":
        status = build_status()
        context = format_context(status)

    answer = ask_llm(question, context)

    return {
        "question": question,
        "intent": intent,
        "answer": answer,
        "used_live_data": status is not None,
        "status": status,
    }