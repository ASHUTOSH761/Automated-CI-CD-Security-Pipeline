"""Deliberately vulnerable demo app. Never deploy this to a public server."""
import sqlite3

from flask import Flask, request

app = Flask(__name__)

# VULNERABILITY 1: hardcoded secret (fake value, for Gitleaks to find)
API_KEY = "kxxoYQDsrZamfnNJHG0gVkU8f4eSl62w"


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
    # VULNERABILITY 2: SQL injection
    query = f"SELECT name FROM users WHERE id = {user_id}"
    rows = get_db().execute(query).fetchall()
    return {"users": [r[0] for r in rows]}


@app.route("/search")
def search():
    # VULNERABILITY 3: reflected cross-site scripting
    q = request.args.get("q", "")
    return f"<p>Results for {q}</p>"


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
