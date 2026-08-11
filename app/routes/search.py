from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlmodel import Session, select

from app.db import get_db
from app.models import Hardware
from app.search import semantic_search
from app.security import get_current_user

router = APIRouter(prefix="/api/search", tags=["search"])


class SearchRequest(BaseModel):
    query: str


class SearchResponse(BaseModel):
    ids: list[int]


@router.post("", response_model=SearchResponse, dependencies=[Depends(get_current_user)])
def search_hardware(payload: SearchRequest, db: Session = Depends(get_db)) -> SearchResponse:
    items = db.exec(select(Hardware)).all()
    hardware = [
        {"id": h.id, "name": h.name, "brand": h.brand, "status": h.status} for h in items
    ]

    ids = semantic_search(payload.query, hardware)
    return SearchResponse(ids=ids)
