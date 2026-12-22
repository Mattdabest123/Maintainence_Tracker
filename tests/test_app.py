"""Tests for the Flask routes in app.py.

Uses Flask's test_client(), which simulates a browser making requests
without starting a real server or opening a network port.
"""

import tracker


def test_homepage_redirects_to_login_when_logged_out(temp_data_file):
    import app as flask_app_module

    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as anonymous_client:
        response = anonymous_client.get("/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_logging_in_unlocks_the_homepage_and_shows_the_username(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Welcome, TestUser" in response.data


def test_add_creates_a_new_request(client):
    client.post(
        "/add",
        data={"unit": "202", "description": "Broken sink", "priority": "High"},
    )
    requests = tracker.load_requests()
    assert len(requests) == 1
    assert requests[0]["unit"] == "202"
    assert requests[0]["description"] == "Broken sink"
    assert requests[0]["priority"] == "High"
    assert requests[0]["done"] is False


def test_mark_done_flips_the_done_flag(client):
    client.post("/add", data={"unit": "1", "description": "x", "priority": "Low"})
    request_id = tracker.load_requests()[0]["id"]

    client.post(f"/done/{request_id}")

    assert tracker.load_requests()[0]["done"] is True


def test_delete_removes_the_request_entirely(client):
    client.post("/add", data={"unit": "1", "description": "x", "priority": "Low"})
    request_id = tracker.load_requests()[0]["id"]

    client.post(f"/delete/{request_id}")

    assert tracker.load_requests() == []


def test_requests_page_splits_pending_and_done_correctly(client):
    client.post("/add", data={"unit": "1", "description": "a", "priority": "High"})
    client.post("/add", data={"unit": "2", "description": "b", "priority": "Low"})
    first_id = tracker.load_requests()[0]["id"]
    client.post(f"/done/{first_id}")

    response = client.get("/requests")

    assert b"Pending (1)" in response.data
    assert b"Done (1)" in response.data


def test_delete_is_blocked_when_logged_out(temp_data_file):
    import app as flask_app_module

    tracker.save_requests(
        [{"id": 1, "unit": "1", "description": "x", "priority": "Low", "done": True}]
    )
    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as anonymous_client:
        anonymous_client.post("/delete/1")

    assert len(tracker.load_requests()) == 1


def test_priority_class_maps_known_and_unknown_values():
    import app as flask_app_module

    assert flask_app_module.priority_class("High") == "priority-high"
    assert flask_app_module.priority_class("medium") == "priority-medium"
    assert flask_app_module.priority_class("low") == "priority-low"
    assert flask_app_module.priority_class("l") == "priority-unknown"
