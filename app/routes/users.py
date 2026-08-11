from fastapi import APIRouter, Depends, HTTPException
from fastapi import status as http_status
from pydantic import BaseModel
from sqlmodel import Session, select

from app.db import get_db
from app.models import User
from app.security import get_current_admin, hash_password

router = APIRouter(prefix="/api/users", tags=["users"])

ALLOWED_EMAIL_DOMAIN = "@booksy.com"


class UserCreate(BaseModel):
    email: str
    password: str
    is_admin: bool = False


class UserPublic(BaseModel):
    id: int
    email: str
    is_admin: bool


@router.post(
    "",
    response_model=UserPublic,
    status_code=http_status.HTTP_201_CREATED,
    dependencies=[Depends(get_current_admin)],
)
def create_user(payload: UserCreate, db: Session = Depends(get_db)) -> UserPublic:
    if not payload.email.endswith(ALLOWED_EMAIL_DOMAIN):
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail=f"Email must end in {ALLOWED_EMAIL_DOMAIN}",
        )

    existing = db.exec(select(User).where(User.email == payload.email)).first()
    if existing is not None:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail="A user with this email already exists",
        )

    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        is_admin=payload.is_admin,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return UserPublic(id=user.id, email=user.email, is_admin=user.is_admin)


@router.get(
    "",
    response_model=list[UserPublic],
    dependencies=[Depends(get_current_admin)],
)
def list_users(db: Session = Depends(get_db)) -> list[UserPublic]:
    users = db.exec(select(User)).all()
    return [UserPublic(id=u.id, email=u.email, is_admin=u.is_admin) for u in users]
