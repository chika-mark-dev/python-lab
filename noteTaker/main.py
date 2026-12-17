from fastapi import Depends, FastAPI, HTTPException
from schema import NoteIn, NoteOut
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import get_db, engine, Base
from models import Note



app = FastAPI()

@app.get("/health", status_code=200)
def health_check():
    return {"status": "ok"}

Base.metadata.create_all(bind=engine)



@app.post("/notes", response_model=NoteOut, status_code=201)
def create_note(note:NoteIn ,db: Session = Depends(get_db)):
    if not note.title.strip() or not note.body.strip():
        raise HTTPException(status_code=400, detail="Title and content are required")
    note = Note(**note.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.get("/notes", response_model=list[NoteOut], status_code=200)
def get_notes(db: Session = Depends(get_db)):
    stmt = select(Note)
    return db.execute(stmt).scalars().all()

@app.get("/notes/{note_id}", response_model=NoteOut, status_code=200)
def get_note(note_id:int, db: Session = Depends(get_db)):
    stmt = select(Note).where(Note.id == note_id)
    note = db.execute(stmt).scalars().first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

@app.put("/notes/{note_id}", response_model=NoteOut)
def update_note(note_id:int, data:NoteIn, db: Session = Depends(get_db)):
    stmt = select(Note).where(Note.id == note_id)
    note = db.execute(stmt).scalars().first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    for key, value in data.model_dump().items():
        setattr(note, key, value)
    db.commit()
    db.refresh(note)
    return note

@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    stmt = select(Note).where(Note.id == note_id)
    note = db.execute(stmt).scalars().first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()