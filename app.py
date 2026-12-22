"""Flask website for the maintenance tracker.

Reuses load_requests/save_requests/next_id from tracker.py so the
website and the command-line tool always read and write the same
data.json file.
"""

from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from models import User, get_session
from tracker import load_requests, next_id, save_requests

app = Flask(__name__)
# A secret key is required for flash messages (the "Added request #4!"
# banner) to work — Flask uses it to sign the session cookie that
# carries the message across the redirect. This app only ever runs on
# your own machine, so a fixed string is fine here.
app.secret_key = "dev-secret-key-for-local-use-only"


def priority_class(priority):
    """Map a priority string to a CSS class name for color-coding."""
    normalized = (priority or "").strip().lower()
    return {
        "high": "priority-high",
        "medium": "priority-medium",
        "low": "priority-low",
    }.get(normalized, "priority-unknown")


app.jinja_env.filters["priority_class"] = priority_class


@app.context_processor
def inject_theme():
    """Make `theme` available in every template automatically.

    A context processor runs before each render_template() call and
    merges its return value into that template's variables, so
    base.html can read {{ theme }} without every single route
    remembering to pass it in by hand.
    """
    if "username" in session:
        db_session = get_session()
        user = db_session.query(User).filter_by(username=session["username"]).first()
        db_session.close()
        if user:
            return {"theme": user.theme}
    return {"theme": "light"}


def login_required(view):
    """Redirect to the login page if nobody is logged in yet.

    Wrapping a route with @login_required runs this check before the
    route's own code every time that page is requested.
    """

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db_session = get_session()
        already_exists = db_session.query(User).filter_by(username=username).first()
        if already_exists:
            db_session.close()
            flash("That username is already taken.")
            return redirect(url_for("signup"))

        new_user = User(username=username, password_hash=generate_password_hash(password))
        db_session.add(new_user)
        db_session.commit()
        db_session.close()

        session["username"] = username
        flash(f"Welcome, {username}! Your account was created.")
        return redirect(url_for("index"))
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db_session = get_session()
        user = db_session.query(User).filter_by(username=username).first()
        db_session.close()

        if user is None or not check_password_hash(user.password_hash, password):
            flash("Incorrect username or password.")
            return redirect(url_for("login"))

        session["username"] = username
        return redirect(url_for("index"))
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))


@app.route("/settings")
@login_required
def settings():
    return render_template("settings.html")


@app.route("/settings/profile", methods=["POST"])
@login_required
def update_profile():
    new_username = request.form["username"].strip()

    db_session = get_session()
    current_user = db_session.query(User).filter_by(username=session["username"]).first()

    if new_username == current_user.username:
        db_session.close()
        flash("No changes made.")
        return redirect(url_for("settings"))

    already_exists = db_session.query(User).filter_by(username=new_username).first()
    if already_exists:
        db_session.close()
        flash("That username is already taken.")
        return redirect(url_for("settings"))

    current_user.username = new_username
    db_session.commit()
    db_session.close()

    session["username"] = new_username
    flash("Username updated.")
    return redirect(url_for("settings"))


@app.route("/settings/password", methods=["POST"])
@login_required
def update_password():
    current_password = request.form["current_password"]
    new_password = request.form["new_password"]
    confirm_password = request.form["confirm_password"]

    db_session = get_session()
    current_user = db_session.query(User).filter_by(username=session["username"]).first()

    if not check_password_hash(current_user.password_hash, current_password):
        db_session.close()
        flash("Current password is incorrect.")
        return redirect(url_for("settings"))

    if new_password != confirm_password:
        db_session.close()
        flash("New passwords don't match.")
        return redirect(url_for("settings"))

    current_user.password_hash = generate_password_hash(new_password)
    db_session.commit()
    db_session.close()

    flash("Password updated.")
    return redirect(url_for("settings"))


@app.route("/settings/theme", methods=["POST"])
@login_required
def update_theme():
    theme = request.form.get("theme")
    if theme not in ("light", "dark"):
        return redirect(url_for("settings"))

    db_session = get_session()
    current_user = db_session.query(User).filter_by(username=session["username"]).first()
    current_user.theme = theme
    db_session.commit()
    db_session.close()

    flash(f"Switched to {theme} mode.")
    return redirect(url_for("settings"))


@app.route("/")
@login_required
def index():
    return render_template("home.html")


@app.route("/requests")
@login_required
def requests_page():
    requests_list = load_requests()
    pending = [r for r in requests_list if not r["done"]]
    done = [r for r in requests_list if r["done"]]
    return render_template("requests.html", pending=pending, done=done)


@app.route("/add", methods=["POST"])
@login_required
def add():
    requests_list = load_requests()
    new_request = {
        "id": next_id(requests_list),
        "unit": request.form["unit"],
        "description": request.form["description"],
        "priority": request.form["priority"],
        "done": False,
    }
    requests_list.append(new_request)
    save_requests(requests_list)
    flash(f"Added request #{new_request['id']}!")
    return redirect(url_for("index"))


@app.route("/done/<int:request_id>", methods=["POST"])
@login_required
def mark_done(request_id):
    requests_list = load_requests()
    for r in requests_list:
        if r["id"] == request_id:
            r["done"] = True
            break
    save_requests(requests_list)
    return redirect(url_for("requests_page"))


@app.route("/delete/<int:request_id>", methods=["POST"])
@login_required
def delete_request(request_id):
    requests_list = load_requests()
    requests_list = [r for r in requests_list if r["id"] != request_id]
    save_requests(requests_list)
    return redirect(url_for("requests_page"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
