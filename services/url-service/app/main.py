import os, secrets, string
from datetime import datetime, timezone
from urllib.parse import urlparse
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl, Field
from .store import store

app = FastAPI(title="LinkForge URL API", version="1.0.0")
origins = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False,
                   allow_methods=["GET", "POST"], allow_headers=["*"])

ALPHABET = string.ascii_letters + string.digits

class CreateURL(BaseModel):
    original_url: HttpUrl

class ClickEvent(BaseModel):
    code: str = Field(min_length=3, max_length=16)
    user_agent: str = Field(default="unknown", max_length=300)

def new_code() -> str:
    return ''.join(secrets.choice(ALPHABET) for _ in range(7))

@app.get("/health")
def health():
    return {"status": "ok", "database_provider": store.provider}

@app.post("/api/urls", status_code=201)
def create_url(payload: CreateURL):
    destination = str(payload.original_url)
    code = new_code()
    for _ in range(5):
        if store.get(f"url#{code}") is None:
            break
        code = new_code()
    else:
        raise HTTPException(503, "Could not allocate a unique short code")
    item = {"id": f"url#{code}", "pk": f"url#{code}", "kind": "url",
            "code": code, "original_url": destination, "clicks": 0}
    store.put(item)
    return {"code": code, "original_url": destination}

@app.get("/api/urls/{code}")
def resolve_url(code: str):
    item = store.get(f"url#{code}")
    if not item or item.get("kind") != "url":
        raise HTTPException(404, "Short link not found")
    return {"code": code, "original_url": item["original_url"]}

@app.post("/api/events/click", status_code=202)
def record_click(event: ClickEvent):
    url = store.get(f"url#{event.code}")
    if not url or url.get("kind") != "url":
        raise HTTPException(404, "Short link not found")
    event_id = f"click#{event.code}#{datetime.now(timezone.utc).timestamp()}#{secrets.token_hex(3)}"
    store.put({"id": event_id, "pk": event_id, "kind": "click",
               "code": event.code, "user_agent": event.user_agent,
               "created_at": datetime.now(timezone.utc).isoformat()})
    url["clicks"] = int(url.get("clicks", 0)) + 1
    store.put(url)
    return {"accepted": True}

@app.get("/api/stats")
def stats():
    urls = store.all_items("url")
    clicks = store.all_items("click")
    return {"total_links": len(urls), "total_clicks": len(clicks)}

@app.get("/api/analytics/{code}")
def analytics_for_code(code: str):
    url = store.get(f"url#{code}")
    if not url or url.get("kind") != "url":
        raise HTTPException(404, "Short link not found")
    events = [e for e in store.all_items("click") if e.get("code") == code]
    return {"code": code, "original_url": url["original_url"],
            "clicks": len(events), "events": events[-100:]}
