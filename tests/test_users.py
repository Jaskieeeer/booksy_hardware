def test_create_user_rejects_non_booksy_domain(client, admin_headers):
    resp = client.post(
        "/api/users",
        json={"email": "someone@gmail.com", "password": "pw123456"},
        headers=admin_headers,
    )
    assert resp.status_code == 400


def test_create_user_rejects_duplicate_email(client, admin_headers):
    first = client.post(
        "/api/users",
        json={"email": "new@booksy.com", "password": "pw123456"},
        headers=admin_headers,
    )
    dup = client.post(
        "/api/users",
        json={"email": "new@booksy.com", "password": "different"},
        headers=admin_headers,
    )
    assert first.status_code == 201
    assert dup.status_code == 409


def test_users_responses_never_include_password_hash(client, admin_headers):
    create_resp = client.post(
        "/api/users",
        json={"email": "new2@booksy.com", "password": "pw123456"},
        headers=admin_headers,
    )
    list_resp = client.get("/api/users", headers=admin_headers)

    assert create_resp.status_code == 201
    assert list_resp.status_code == 200
    for payload in (create_resp.json(), *list_resp.json()):
        assert "password_hash" not in payload
        assert "password" not in payload
