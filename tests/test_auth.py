from datetime import datetime, timedelta, timezone

import jwt

from app.security import JWT_ALGORITHM, JWT_SECRET
from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD
from tests.helpers import login_headers, make_user


def test_login_rejects_wrong_password_and_wrong_email_identically(client):
    wrong_password = client.post(
        "/api/auth/login", json={"email": ADMIN_EMAIL, "password": "not-the-password"}
    )
    wrong_email = client.post(
        "/api/auth/login", json={"email": "nobody@booksy.com", "password": "irrelevant"}
    )

    assert wrong_password.status_code == 401
    assert wrong_email.status_code == 401
    assert wrong_password.json() == wrong_email.json()
    assert wrong_password.json()["detail"] == "Invalid email or password"


def test_protected_route_boundary(client, engine, admin_headers):
    # missing token
    assert client.get("/api/me").status_code == 401

    # invalid token
    bad = {"Authorization": "Bearer not-a-real-token"}
    assert client.get("/api/me", headers=bad).status_code == 401

    # expired token
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(hours=1)},
        JWT_SECRET,
        algorithm=JWT_ALGORITHM,
    )
    expired_headers = {"Authorization": f"Bearer {expired}"}
    assert client.get("/api/me", headers=expired_headers).status_code == 401

    # valid token but non-admin hitting an admin-only route
    make_user(engine, "user@booksy.com", "pw123456", is_admin=False)
    user_headers = login_headers(client, "user@booksy.com", "pw123456")
    assert client.get("/api/users", headers=user_headers).status_code == 403

    # valid admin token succeeds on the same route
    assert client.get("/api/users", headers=admin_headers).status_code == 200
