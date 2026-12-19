from fastapi import FastAPI, Depends, HTTPException
from models import Links
from schema import LinksIn, LinksOut
from sqlalchemy.orm import Session
from sqlalchemy import select
import secrets
import string
from database import get_db, engine, Base
from fastapi.responses import RedirectResponse
from datetime import datetime, timedelta,timezone
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
app = FastAPI()

Base.metadata.create_all(bind=engine)


CODE_LENGTH = 7
MAX_ATTEMPTS = 5

def generate_short_code(length=CODE_LENGTH):
    characters = string.ascii_letters + string.digits

    return ''.join(
        secrets.choice(characters)
        for _ in range(length)
    )

    
def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)

@app.get("/health", status_code=200)
def health_check():
    return {"Status": "Ok"}

@app.post("/links", status_code=201, response_model=LinksOut)
def create(link:LinksIn, db:Session=Depends(get_db)):    
    if link.expires_in_days is not None:
        expires_at = utc_now() + timedelta(days=link.expires_in_days)
    else:
        expires_at = None
    
    for _ in range(MAX_ATTEMPTS):
        new_link = Links(
            url=str(link.url),
            short_code=generate_short_code(),
            expires_at=expires_at
        )
        db.add(new_link)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            continue
        db.refresh(new_link)
        return new_link
    raise HTTPException(
        status_code=503,
        detail="Could not create a link, please try again",
    )

@app.get("/{short_code}", status_code=302)
def redirect_url(short_code: str, db: Session = Depends(get_db)):
    result = db.scalar(
        select(Links).where(Links.short_code == short_code)
    )
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )
    if result.expires_at is not None:
        if result.expires_at <= utc_now():
            raise HTTPException(
                status_code=410,
                detail="Short URL expired"
            )

    db.execute(
        update(Links)
        .where(Links.id == result.id)
        .values(count=Links.count + 1)
    )
    #result.count += 1

    db.commit()

    return RedirectResponse(
        url=str(result.url),
        status_code=302
    )

@app.get("/links/{short_code}/stats", status_code=200, response_model=LinksOut)
def short_code_stats(short_code:str, db:Session=Depends(get_db)):
    response = db.scalar(select(Links).where(Links.short_code==short_code))
    if response is None:
        raise HTTPException(status_code=404, detail="short code not found")
    return response


# future protected route
# @app.get("/link/all", status_code=200, response_model=list[LinksOut])
# def all_short_code_stats(db:Session=Depends(get_db)):
#     response = db.scalars(select(Links)).all()
#     return response