from fastapi import FastAPI, HTTPException

from app.schemas import AskRequest, AskResponse
from app.services.agent import answer_question
from app.services.status_service import build_status

app = FastAPI(title="Solar Storm Agent")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/status")
def status():
    try:
        return build_status()
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    try:
        return answer_question(req.question)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))