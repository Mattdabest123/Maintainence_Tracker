"""Tests for the real signup/login flow (hashed passwords, not fake)."""


def test_signup_creates_account_and_logs_in(temp_data_file):
    import app as flask_app_module

    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as test_client:
        response = test_client.post(
            "/signup",
            data={"username": "Alice", "password": "secret123"},
            follow_redirects=True,
        )

    assert b"Welcome, Alice" in response.data


def test_signup_rejects_a_duplicate_username(temp_data_file):
    import app as flask_app_module

    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as test_client:
        test_client.post("/signup", data={"username": "Bob", "password": "first"})
        response = test_client.post(
            "/signup",
            data={"username": "Bob", "password": "second"},
            follow_redirects=True,
        )

    assert b"already taken" in response.data


def test_login_fails_with_the_wrong_password(temp_data_file):
    import app as flask_app_module

    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as signup_client:
        signup_client.post("/signup", data={"username": "Carol", "password": "correct"})

    with flask_app_module.app.test_client() as login_client:
        login_client.post("/login", data={"username": "Carol", "password": "wrong"})
        home_response = login_client.get("/")

    assert home_response.status_code == 302


def test_login_succeeds_with_the_right_password(temp_data_file):
    import app as flask_app_module

    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as signup_client:
        signup_client.post("/signup", data={"username": "Dave", "password": "letmein"})

    with flask_app_module.app.test_client() as login_client:
        login_client.post("/login", data={"username": "Dave", "password": "letmein"})
        home_response = login_client.get("/")

    assert home_response.status_code == 200
    assert b"Welcome, Dave" in home_response.data


def test_logout_locks_the_site_again(client):
    assert client.get("/").status_code == 200

    client.post("/logout")

    assert client.get("/").status_code == 302
