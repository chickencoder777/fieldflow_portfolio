from tests.conftest import login


def test_bad_password_rejected(client):
    assert (
        client.post(
            "/api/login", json={"username": "manager", "password": "bad"}
        ).status_code
        == 401
    )


def test_private_api_requires_login(client):
    assert client.get("/api/dashboard").status_code == 401


def test_technician_cannot_view_reports(client):
    login(client, "tech")
    assert client.get("/api/reports").status_code == 403


def test_only_admin_can_view_users(client):
    login(client, "manager")
    assert client.get("/api/users").status_code == 403
    client.post("/api/logout")
    login(client, "admin")
    assert client.get("/api/users").status_code == 200


def test_manager_can_list_only_active_technicians_for_assignment(client):
    login(client, "manager")
    response = client.get("/api/technicians")
    assert response.status_code == 200
    assert response.json() == [{"id": 3, "full_name": "Taylor Chen"}]

    client.post("/api/logout")
    login(client, "tech")
    assert client.get("/api/technicians").status_code == 403


def test_manager_can_create_work_order(client):
    login(client)
    r = client.post(
        "/api/work-orders",
        json={
            "title": "Replace damaged belt",
            "description": "Belt is frayed and requires replacement.",
            "site_id": 1,
            "asset_id": 1,
            "assigned_to": 3,
            "priority": "High",
        },
    )
    assert r.status_code == 200 and r.json()["id"] > 0


def test_technician_cannot_create_work_order(client):
    login(client, "tech")
    r = client.post(
        "/api/work-orders",
        json={
            "title": "New maintenance task",
            "description": "This is a sufficiently detailed task",
            "site_id": 1,
        },
    )
    assert r.status_code == 403


def test_asset_must_belong_to_selected_site(client):
    login(client)
    r = client.post(
        "/api/work-orders",
        json={
            "title": "Wrong site asset",
            "description": "This should fail validation",
            "site_id": 2,
            "asset_id": 1,
        },
    )
    assert r.status_code == 422


def test_invalid_status_rejected(client):
    login(client)
    assert (
        client.patch("/api/work-orders/1/status", json={"status": "Magic"}).status_code
        == 422
    )


def test_technician_sees_assigned_work_only(client):
    login(client, "tech")
    rows = client.get("/api/work-orders").json()
    assert rows and all(r["assigned_to"] == 3 for r in rows)
