import secrets
import string

from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import select, update
from fastapi.responses import RedirectResponse

from app.models.links import Links
from app.schemas.links import LinksIn
from app.core.time import utc_now

MAX_ATTEMPTS = 5
CODE_LENGTH = 7

def generate_short_code(length=CODE_LENGTH):
    characters = string.ascii_letters + string.digits

    return ''.join(
        secrets.choice(characters)
        for _ in range(length)
    )
    
def create_link(link:LinksIn, db:Session):
    if link.expires_in_days is not None:
        expires_at = utc_now() + timedelta(days=link.expires_in_days)
    else:
        expires_at = None
        
    for _ in range(MAX_ATTEMPTS):
        new_link = Links(
            url=str(link.url),
            short_code= generate_short_code(),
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
    
def redirect(short_code:str, db:Session):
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

def short_code_stats_service(short_code:str, db:Session):
    response = db.scalar(select(Links).where(Links.short_code==short_code))
    if response is None:
        raise HTTPException(status_code=404, detail="short code not found")
    return response