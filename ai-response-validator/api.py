"""FastAPI server: serves the dashboard at / and real validation at POST /api/validate."""
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from validator import db
from validator.pipeline import validate

app = FastAPI(title="AI Eval Sentinel")
_verifier = None


class Req(BaseModel):
    question: str = ""
    answer: str


@app.post("/api/validate")
def api_validate(req: Req):
    global _verifier
    if _verifier is None:
        from validator.nli import NLIVerifier
        _verifier = NLIVerifier()
    try:
        rep = validate(req.question, req.answer, verifier=_verifier).to_dict()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    db.save(rep)
    return rep


@app.get("/api/history")
def api_history():
    return [dict(zip(("id", "created_at", "question", "support_score", "risk"), r)) for r in db.list_reports()]


@app.get("/")
def index():
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))
