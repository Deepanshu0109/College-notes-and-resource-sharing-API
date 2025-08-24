import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "college_notes.settings")

import django
django.setup()

from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl
from django.db.models import Q
from notes.models import Note

# ---------- Pydantic Schemas ----------
class NoteIn(BaseModel):
    title: str
    subject: str
    url: HttpUrl
    description: Optional[str] = None

class NoteOut(BaseModel):
    id: int
    title: str
    subject: str
    url: str
    description: Optional[str]
    created_at: str

# ---------- FastAPI App ----------
app = FastAPI(title="College Notes & Resource Sharing API")

# Serve frontend from /static + root "/"
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", include_in_schema=False)
def home():
    return FileResponse("static/index.html")

# CORS (allow browser to call API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Endpoints ----------
@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/notes/", response_model=NoteOut)
def create_note(data: NoteIn):
    obj = Note.objects.create(
        title=data.title.strip(),
        subject=data.subject.strip(),
        url=str(data.url),
        description=(data.description or "").strip(),
    )
    return {
        "id": obj.id, "title": obj.title, "subject": obj.subject,
        "url": obj.url, "description": obj.description or None,
        "created_at": obj.created_at.isoformat()
    }

@app.get("/notes/", response_model=List[NoteOut])
def list_notes():
    qs = Note.objects.all().order_by("-id").values(
        "id", "title", "subject", "url", "description", "created_at"
    )
    return [
        {
            "id": r["id"], "title": r["title"], "subject": r["subject"],
            "url": r["url"], "description": r["description"] or None,
            "created_at": r["created_at"].isoformat()
        }
        for r in qs
    ]

@app.get("/notes/{pk}/", response_model=NoteOut)
def get_note(pk: int):
    try:
        obj = Note.objects.get(pk=pk)
    except Note.DoesNotExist:
        raise HTTPException(404, "Note not found")
    return {
        "id": obj.id, "title": obj.title, "subject": obj.subject,
        "url": obj.url, "description": obj.description or None,
        "created_at": obj.created_at.isoformat()
    }

@app.delete("/notes/{pk}/")
def delete_note(pk: int):
    deleted, _ = Note.objects.filter(pk=pk).delete()
    if deleted == 0:
        raise HTTPException(404, "Note not found")
    return {"deleted": pk}

@app.get("/notes/search/", response_model=List[NoteOut])
def search_notes(q: str = Query(..., min_length=1)):
    qs = Note.objects.filter(
        Q(title__icontains=q) | Q(subject__icontains=q) | Q(description__icontains=q)
    ).order_by("-id").values("id", "title", "subject", "url", "description", "created_at")
    return [
        {
            "id": r["id"], "title": r["title"], "subject": r["subject"],
            "url": r["url"], "description": r["description"] or None,
            "created_at": r["created_at"].isoformat()
        }
        for r in qs
    ]
