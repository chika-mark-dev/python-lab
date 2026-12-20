from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.links import LinksIn, LinksOut
from app.services.link_services import create_link, redirect, short_code_stats_service

router = APIRouter()


@router.get("/health", status_code=200)
def health_check():
    return {"Status": "Ok"}

@router.post("/links", status_code=201, response_model=LinksOut)
def create(link:LinksIn, db:Session=Depends(get_db)):
    return create_link(link, db)  
    

@router.get("/{short_code}", status_code=302)
def redirect_url(short_code: str, db: Session = Depends(get_db)):
   return redirect(short_code, db) 

   

@router.get("/links/{short_code}/stats", status_code=200, response_model=LinksOut)
def short_code_stats(short_code:str, db:Session=Depends(get_db)):
    return short_code_stats_service(short_code, db)   
