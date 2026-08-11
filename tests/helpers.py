from sqlmodel import Session

from app.models import Hardware, User
from app.security import hash_password


def make_user(engine, email: str, password: str, is_admin: bool = False) -> User:
    with Session(engine) as session:
        user = User(email=email, password_hash=hash_password(password), is_admin=is_admin)
        session.add(user)
        session.commit()
        session.refresh(user)
        return user


def make_hardware(engine, **overrides) -> Hardware:
    defaults = {"name": "Test Device", "brand": "Acme", "status": "Available"}
    defaults.update(overrides)
    with Session(engine) as session:
        item = Hardware(**defaults)
        session.add(item)
        session.commit()
        session.refresh(item)
        return item


def login_headers(client, email: str, password: str) -> dict:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
