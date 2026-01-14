from fastapi import FastAPI, Request, Header, HTTPException
from pydantic import BaseModel, Field
import hmac, hashlib, os, time
from app.config import DATABASE_URL, WEBHOOK_SECRET
from app.storage import get_conn, insert_message, query_messages, stats
from app.models import init_db
from app.metrics import inc_http, inc_webhook, render

app = FastAPI()
conn = get_conn(DATABASE_URL.replace("sqlite:///", ""))

init_db(conn)

class WebhookMsg(BaseModel):
    message_id: str = Field(..., min_length=1)
    from_: str = Field(..., alias="from", pattern=r"^\+\d+$")
    to: str = Field(..., pattern=r"^\+\d+$")
    ts: str
    text: str | None = Field(None, max_length=4096)

@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/ready")
def ready():
    if not WEBHOOK_SECRET:
        raise HTTPException(503)
    return {"status": "ready"}

@app.post("/webhook")
async def webhook(request: Request, x_signature: str = Header(None)):
    raw = await request.body()

    sig = hmac.new(
        WEBHOOK_SECRET.encode(),
        raw,
        hashlib.sha256
    ).hexdigest()

    if not x_signature or not hmac.compare_digest(sig, x_signature):
        inc_webhook("invalid_signature")
        raise HTTPException(401, detail="invalid signature")

    data = await request.json()
    result = insert_message(conn, data)
    inc_webhook(result)
    return {"status": "ok"}

@app.get("/messages")
def messages(limit: int = 50, offset: int = 0, from_: str = None, since: str = None, q: str = None):
    total, rows = query_messages(conn, limit, offset, from_, since, q)
    return {
        "data": rows,
        "total": total,
        "limit": limit,
        "offset": offset
    }

@app.get("/stats")
def stats_api():
    return stats(conn)

@app.get("/metrics")
def metrics():
    return render()
