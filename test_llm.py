from app.config import GROQ_MODEL, GROQ_API_KEY
from app.services.llm_service import ask_llm

print("Model being used:", GROQ_MODEL)
print("Key loaded:", bool(GROQ_API_KEY))
print(ask_llm("What is a solar flare?"))