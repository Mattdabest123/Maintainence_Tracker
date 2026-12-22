"""Tests for the account settings page (profile + password changes)."""


def test_settings_page_shows_the_current_username(client):
    response = client.get("/settings")
    assert response.status_code == 200
    assert b'value="TestUser"' in response.data


def test_new_accounts_default_to_light_theme(client):
    response = client.get("/")
    assert b'data-theme="light"' in response.data


def test_switching_to_dark_theme_persists_and_applies_everywhere(client):
    response = client.post("/settings/theme", data={"theme": "dark"}, follow_redirects=True)
    assert b"Switched to dark mode." in response.data

    home_response = client.get("/")
    assert b'data-theme="dark"' in home_response.data

    requests_response = client.get("/requests")
    assert b'data-theme="dark"' in requests_response.data


def test_invalid_theme_value_is_ignored(client):
    client.post("/settings/theme", data={"theme": "rainbow"})
    response = client.get("/")
    assert b'data-theme="light"' in response.data


def test_update_profile_renames_the_account(client):
    response = client.post(
        "/settings/profile", data={"username": "RenamedUser"}, follow_redirects=True
    )
    assert b"Username updated." in response.data

    home_response = client.get("/")
    assert b"Welcome, RenamedUser" in home_response.data


def test_update_profile_rejects_a_username_that_is_already_taken(temp_data_file):
    import app as flask_app_module

    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as other_client:
        other_client.post("/signup", data={"username": "Taken", "password": "x"})

    with flask_app_module.app.test_client() as test_client:
        test_client.post("/signup", data={"username": "Mine", "password": "x"})
        response = test_client.post(
            "/settings/profile", data={"username": "Taken"}, follow_redirects=True
        )

    assert b"already taken" in response.data


def test_update_password_requires_the_correct_current_password(client):
    response = client.post(
        "/settings/password",
        data={
            "current_password": "WRONG",
            "new_password": "newpass123",
            "confirm_password": "newpass123",
        },
        follow_redirects=True,
    )
    assert b"Current password is incorrect." in response.data


def test_update_password_requires_matching_confirmation(client):
    response = client.post(
        "/settings/password",
        data={
            "current_password": "x",
            "new_password": "newpass123",
            "confirm_password": "different",
        },
        follow_redirects=True,
    )
    assert b"don&#39;t match" in response.data or b"don't match" in response.data


def test_update_password_succeeds_and_the_new_password_works(temp_data_file):
    import app as flask_app_module

    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as signup_client:
        signup_client.post("/signup", data={"username": "Erin", "password": "oldpass"})
        response = signup_client.post(
            "/settings/password",
            data={
                "current_password": "oldpass",
                "new_password": "newpass",
                "confirm_password": "newpass",
            },
            follow_redirects=True,
        )
        assert b"Password updated." in response.data

    with flask_app_module.app.test_client() as login_client:
        login_client.post("/login", data={"username": "Erin", "password": "newpass"})
        home_response = login_client.get("/")

    assert home_response.status_code == 200
