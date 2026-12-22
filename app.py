"""Flask website for the maintenance tracker.

Reuses load_requests/save_requests/next_id from tracker.py so the
website and the command-line tool always read and write the same
data.json file.
"""

from flask import Flask, redirect, render_template, request, url_for

from tracker import load_requests, next_id, save_requests

app = Flask(__name__)


def priority_class(priority):
    """Map a priority string to a CSS class name for color-coding."""
    normalized = (priority or "").strip().lower()
    return {
        "high": "priority-high",
        "medium": "priority-medium",
        "low": "priority-low",
    }.get(normalized, "priority-unknown")


app.jinja_env.filters["priority_class"] = priority_class


@app.route("/")
def index():
    requests_list = load_requests()
    pending = [r for r in requests_list if not r["done"]]
    done = [r for r in requests_list if r["done"]]
    return render_template("index.html", pending=pending, done=done)


@app.route("/add", methods=["POST"])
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
    return redirect(url_for("index"))


@app.route("/done/<int:request_id>", methods=["POST"])
def mark_done(request_id):
    requests_list = load_requests()
    for r in requests_list:
        if r["id"] == request_id:
            r["done"] = True
            break
    save_requests(requests_list)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
