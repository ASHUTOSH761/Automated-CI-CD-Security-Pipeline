"""Demo app with the planted vulnerabilities fixed."""
import os
import sqlite3

from flask import Flask, request
from markupsafe import escape

app = Flask(__name__)

# The secret now comes from the environment
API_KEY = os.environ.get("API_KEY")


def get_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    db.execute("INSERT INTO users (name) VALUES ('alice'), ('bob')")
    return db


@app.route("/")
def home():
    return '<h1>Demo app</h1><a href="/user?id=1">User 1</a> <a href="/search?q=test">Search</a>'


@app.route("/user")
def user():
    user_id = request.args.get("id", "1")
    # Parameterised query: input is treated as data, not SQL
    rows = get_db().execute("SELECT name FROM users WHERE id = ?", (user_id,)).fetchall()
    return {"users": [r[0] for r in rows]}


@app.route("/search")
def search():
    # Escape user input before putting it in HTML
    q = request.args.get("q", "")
    return f"<p>Results for {escape(q)}</p>"


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
