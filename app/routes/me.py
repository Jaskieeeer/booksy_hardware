from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.models import User
from app.security import get_current_user

router = APIRouter()


class MeResponse(BaseModel):
    id: int
    email: str
    is_admin: bool


@router.get("/api/me", response_model=MeResponse)
def get_me(user: User = Depends(get_current_user)) -> MeResponse:
    return MeResponse(id=user.id, email=user.email, is_admin=user.is_admin)
