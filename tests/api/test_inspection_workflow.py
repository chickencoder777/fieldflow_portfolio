from tests.conftest import login


def test_failed_inspection_creates_high_priority_corrective_order(client):
    login(client, "inspector")
    r = client.post(
        "/api/inspections",
        json={
            "asset_id": 1,
            "result": "Failed",
            "notes": "Excessive vibration detected during inspection.",
        },
    )
    assert r.status_code == 200
    wid = r.json()["corrective_work_order_id"]
    assert wid
    order = next(x for x in client.get("/api/work-orders").json() if x["id"] == wid)
    assert order["priority"] == "High" and order["source"] == "Inspection"


def test_passed_inspection_does_not_create_order(client):
    login(client, "inspector")
    r = client.post(
        "/api/inspections",
        json={
            "asset_id": 1,
            "result": "Passed",
            "notes": "All checklist items passed.",
        },
    )
    assert r.status_code == 200 and r.json()["corrective_work_order_id"] is None


def test_failed_inspection_marks_asset_needs_service(client):
    login(client, "inspector")
    client.post(
        "/api/inspections",
        json={"asset_id": 2, "result": "Failed", "notes": "Filter housing is damaged."},
    )
    a = next(x for x in client.get("/api/assets").json() if x["id"] == 2)
    assert a["status"] == "Needs Service"
