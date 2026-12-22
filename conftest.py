"""Shared pytest fixtures.

Living at the project root (next to tracker.py and app.py) means
pytest adds this folder to sys.path, so every test file can just
`import tracker` and `import app` without extra setup.
"""

import pytest

import models


@pytest.fixture
def temp_data_file(tmp_path, monkeypatch):
    """Point models.DB_FILE at a throwaway database for one test.

    tmp_path is a pytest-provided scratch folder, deleted automatically
    after the test. monkeypatch undoes the DB_FILE swap once the test
    ends, so nothing here ever touches the real maintenance.db.
    """
    db_file = tmp_path / "test.db"
    monkeypatch.setattr(models, "DB_FILE", str(db_file))
    return db_file


@pytest.fixture
def client(temp_data_file):
    """A Flask test client with a freshly signed-up, logged-in account.

    Signing up creates the account AND logs it in (one request), using
    the same temp database as the rest of the test.
    """
    import app as flask_app_module

    flask_app_module.app.config["TESTING"] = True
    with flask_app_module.app.test_client() as test_client:
        test_client.post("/signup", data={"username": "TestUser", "password": "x"})
        yield test_client
