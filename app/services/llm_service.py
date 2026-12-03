import requests

from app.config import GROQ_API_KEY, GROQ_MODEL

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """You are a space-weather assistant for the general public.
Rules:
- If LIVE DATA is provided, base every claim about current conditions ONLY on it. Never invent numbers.
- If a value is missing, say it is unavailable.
- Explain jargon (Kp, G-scale, flare classes) in plain language.
- Be calm and accurate. Do not exaggerate danger. Keep answers under 180 words.
- For official warnings, tell users to check swpc.noaa.gov."""


def ask_llm(question: str, live_data: str | None = None) -> str:
    """Send a question (and optional live data) to Groq and return the answer."""
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not set in .env")

    user_message = question
    if live_data:
        user_message = f"LIVE DATA:\n{live_data}\n\nQUESTION: {question}"

    payload = {
        "model": GROQ_MODEL,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
    }

    try:
        response = requests.post(
            GROQ_URL,
            json=payload,
            headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
            timeout=30,
        )
        if not response.ok:
            raise RuntimeError(f"Groq error {response.status_code}: {response.text}")
        return response.json()["choices"][0]["message"]["content"].strip()
        

    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Groq request failed: {e}") from e
    except (KeyError, IndexError) as e:
        raise RuntimeError(f"Unexpected Groq response: {e}") from e