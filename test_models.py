import requests
from app.config import GROQ_API_KEY

r = requests.get(
    "https://api.groq.com/openai/v1/models",
    headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
    timeout=30,
)
print(r.status_code)
for m in r.json().get("data", []):
    print(m["id"])