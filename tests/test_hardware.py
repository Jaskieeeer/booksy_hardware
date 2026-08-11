import pytest

from tests.helpers import login_headers, make_hardware, make_user


@pytest.mark.parametrize("status", ["In Use", "Repair"])
def test_rent_rejected_when_not_available(client, engine, status):
    item = make_hardware(engine, status=status)
    make_user(engine, "alice@booksy.com", "pw123456")
    alice = login_headers(client, "alice@booksy.com", "pw123456")

    resp = client.post(f"/api/hardware/{item.id}/rent", headers=alice)
    assert resp.status_code == 409


def test_rent_missing_hardware_404(client, engine):
    make_user(engine, "alice@booksy.com", "pw123456")
    alice = login_headers(client, "alice@booksy.com", "pw123456")

    resp = client.post("/api/hardware/9999/rent", headers=alice)
    assert resp.status_code == 404


def test_rent_success_sets_status_and_assigned_to(client, engine):
    item = make_hardware(engine, status="Available")
    make_user(engine, "alice@booksy.com", "pw123456")
    alice = login_headers(client, "alice@booksy.com", "pw123456")

    resp = client.post(f"/api/hardware/{item.id}/rent", headers=alice)
    assert resp.status_code == 200
    assert resp.json()["status"] == "In Use"
    assert resp.json()["assigned_to"] == "alice@booksy.com"


def test_return_forbidden_for_uninvolved_user(client, engine):
    item = make_hardware(engine, status="In Use", assigned_to="alice@booksy.com")
    make_user(engine, "alice@booksy.com", "pw123456")
    make_user(engine, "bob@booksy.com", "pw123456")
    bob = login_headers(client, "bob@booksy.com", "pw123456")

    resp = client.post(f"/api/hardware/{item.id}/return", headers=bob)
    assert resp.status_code == 403


def test_return_allowed_for_admin_even_if_not_assigned(client, engine, admin_headers):
    item = make_hardware(engine, status="In Use", assigned_to="alice@booksy.com")

    resp = client.post(f"/api/hardware/{item.id}/return", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "Available"
    assert resp.json()["assigned_to"] is None


def test_return_guard_precedence_409_before_403(client, engine):
    # Already-Available, assigned_to already cleared. Even the original
    # renter (whose email no longer matches assigned_to=None) must get
    # 409 "not In Use", not 403 "forbidden" — the state check runs
    # before the identity check.
    item = make_hardware(engine, status="Available", assigned_to=None)
    make_user(engine, "alice@booksy.com", "pw123456")
    alice = login_headers(client, "alice@booksy.com", "pw123456")

    resp = client.post(f"/api/hardware/{item.id}/return", headers=alice)
    assert resp.status_code == 409


def test_return_missing_hardware_404(client, engine):
    make_user(engine, "alice@booksy.com", "pw123456")
    alice = login_headers(client, "alice@booksy.com", "pw123456")

    resp = client.post("/api/hardware/9999/return", headers=alice)
    assert resp.status_code == 404


def test_repair_clears_assigned_to_when_leaving_in_use(client, engine, admin_headers):
    item = make_hardware(engine, status="In Use", assigned_to="alice@booksy.com")

    resp = client.post(
        f"/api/hardware/{item.id}/repair", json={"to": "Repair"}, headers=admin_headers
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "Repair"
    assert resp.json()["assigned_to"] is None


def test_repair_does_not_touch_assigned_to_when_not_leaving_in_use(
    client, engine, admin_headers
):
    item = make_hardware(engine, status="Repair", assigned_to=None)

    resp = client.post(
        f"/api/hardware/{item.id}/repair", json={"to": "Available"}, headers=admin_headers
    )
    assert resp.status_code == 200
    assert resp.json()["assigned_to"] is None


def test_repair_invalid_target_is_422(client, engine, admin_headers):
    item = make_hardware(engine, status="Available")

    resp = client.post(
        f"/api/hardware/{item.id}/repair", json={"to": "Broken"}, headers=admin_headers
    )
    assert resp.status_code == 422


def test_delete_blocked_while_in_use(client, engine, admin_headers):
    item = make_hardware(engine, status="In Use", assigned_to="alice@booksy.com")

    resp = client.delete(f"/api/hardware/{item.id}", headers=admin_headers)
    assert resp.status_code == 409


@pytest.mark.parametrize("status", ["Available", "Repair"])
def test_delete_allowed_when_not_in_use(client, engine, admin_headers, status):
    item = make_hardware(engine, status=status)

    resp = client.delete(f"/api/hardware/{item.id}", headers=admin_headers)
    assert resp.status_code == 204


def test_create_hardware_ignores_client_status_and_forces_available(client, admin_headers):
    resp = client.post(
        "/api/hardware",
        json={"name": "Sneaky", "brand": "Acme", "status": "Repair"},
        headers=admin_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "Available"


def test_create_hardware_rejects_future_purchase_date(client, admin_headers):
    resp = client.post(
        "/api/hardware",
        json={"name": "Future Thing", "brand": "Acme", "purchase_date": "2099-01-01"},
        headers=admin_headers,
    )
    assert resp.status_code == 400
