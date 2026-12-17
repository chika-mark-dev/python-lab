from fastapi import FastAPI, Depends, HTTPException
from models import Links
from schema import LinksIn, LinksOut
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import get_db, engine, Base
from fastapi.responses import RedirectResponse
app = FastAPI()

Base.metadata.create_all(bind=engine)

import secrets
import string

def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits

    return ''.join(
        secrets.choice(characters)
        for _ in range(length)
    )

@app.get("/health", status_code=200)
def health_check():
    return {"Status": "Ok"}

@app.post("/", status_code=201, response_model=LinksOut)
def create(link:LinksIn, db:Session=Depends(get_db)):
    if not link.url.strip():
        raise HTTPException(status_code=404, details="link cannot be empty")
    new_link = Links(**link.model_dump())
    new_link.short_code =  generate_short_code(len(link.url))
    db.add(new_link)
    db.commit()
    db.refresh(new_link)
    return new_link

@app.get("/{short_code}", status_code=200)
def redirect_url(short_code:str, db:Session=Depends(get_db)):
    result = db.scalar(select(Links).where(Links.short_code==short_code))
    if result == None:
        raise HTTPException(status_code=404, details="Short url not found")
        
    result.count += 1
    db.commit()
    db.refresh(result)
    return RedirectResponse(url=result.url, status_code=302)
