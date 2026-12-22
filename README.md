# 🔧 Maintenance Tracker

A full-stack web app for logging and tracking property maintenance requests —
built on top of a simple command-line tool, then grown step by step into a
Flask + SQLite site with real authentication, a REST-style route structure,
an automated test suite, and a light/dark UI.

Both the original CLI tool and the website read and write the **same
database**, so either one works as the "front end" for the same data.

## Screenshots

| Log In | Home |
|---|---|
| ![Login page](docs/screenshots/login.jpg) | ![Home page](docs/screenshots/home.jpg) |

| All Requests | Settings |
|---|---|
| ![Requests page](docs/screenshots/requests.jpg) | ![Settings page](docs/screenshots/settings.jpg) |

**Dark mode**, switched per-account and applied everywhere via one CSS variable swap:

![Dark mode](docs/screenshots/dark-mode.jpg)

## Features

- **Add / track / resolve requests** — unit, description, and a color-coded
  priority (High/Medium/Low), split into Pending and Done lists.
- **Accounts with real authentication** — passwords are hashed
  (`werkzeug.security`), never stored or logged in plain text.
- **Account settings** — change your username or password, delete requests
  (with a confirm step, since it's permanent), and switch themes.
- **Light/dark mode**, saved to your account so it's consistent across
  devices, not just the browser.
- **A CLI** (`tracker.py`) that still works standalone, backed by the exact
  same SQLite database as the website.
- **26 automated tests** (pytest) covering the data layer and every route,
  each run against a disposable temp database so tests can never touch real
  data.

## Tech stack

| Layer | Choice |
|---|---|
| Backend | Python, Flask |
| Database | SQLite, via SQLAlchemy (no raw SQL) |
| Auth | Hashed passwords (`werkzeug.security`), server-side sessions |
| Frontend | Jinja2 templates, hand-written CSS (custom properties for theming), vanilla JS |
| Testing | pytest, Flask's `test_client()`, isolated temp databases |

No frontend framework, build step, or ORM beyond SQLAlchemy's core — deliberately
kept to a small, readable stack given the project's size.

## How it's put together

- **One data layer, two front ends.** `models.py` defines the database
  tables and a `get_session()` helper. `tracker.py` (CLI) and `app.py`
  (website) both import from it, so a request added from the terminal shows
  up on the website and vice versa.
- **JSON → SQLite migration.** The project started by storing requests in a
  flat `data.json` file. `migrate_from_json.py` is the one-time script that
  carried existing data into SQLite when the storage layer was swapped out
  — kept in the repo as a record of that migration.
- **Schema evolution without a full migration tool.** When a `theme` column
  was added to the `User` table after accounts already existed,
  `models.py` checks for it on startup and adds it with `ALTER TABLE` if an
  older database is missing it, defaulting existing accounts to light mode.
  (A larger project would reach for Alembic; this one didn't need it yet.)
- **`login_required`** is a decorator (`app.py`) that wraps any route
  needing an active session, redirecting to `/login` otherwise — applied to
  every route except the login/signup pages themselves.
- **Theme is injected globally** via a Flask `context_processor`, so every
  template can read `{{ theme }}` without each route passing it in by hand.

## Project structure

```
maintenance-tracker/
├── app.py                  Flask routes (auth, requests, settings)
├── tracker.py               Command-line interface
├── models.py                SQLAlchemy models + session handling
├── migrate_from_json.py      One-time JSON → SQLite migration script
├── requirements.txt
├── templates/
│   ├── base.html             Shared layout (nav, flash messages)
│   ├── home.html, requests.html, settings.html
│   └── login.html, signup.html
├── static/style.css           All styling, incl. light/dark theme variables
├── tests/
│   ├── test_tracker.py        Data layer
│   ├── test_app.py            Core routes (add/done/delete)
│   ├── test_auth.py           Signup/login/logout
│   └── test_settings.py       Profile/password/theme settings
└── conftest.py                Shared pytest fixtures (isolated temp DB)
```

## Running it locally

```bash
git clone https://github.com/Mattdabest123/Maintainence_Tracker.git
cd Maintainence_Tracker

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python app.py                      # → http://127.0.0.1:5001
```

Or use the CLI directly, against the same database:

```bash
python tracker.py
```

## Running the tests

```bash
pip install pytest   # already in requirements.txt
python -m pytest -v
```

Every test runs against a throwaway database (see `conftest.py`), so running
the suite never touches real data.
