from flask import Flask, request, redirect, render_template, g, url_for, flash, abort
import sqlite3, string, random
from datetime import datetime

DB_PATH = "urls.db"
SHORT_LENGTH = 6
ALPHABET = string.ascii_letters + string.digits

app = Flask(__name__)
app.secret_key = "replace-this-with-a-secure-random-key"


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    db.execute(
        """CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            original_url TEXT NOT NULL,
            created_at TEXT NOT NULL,
            visits INTEGER DEFAULT 0
        )"""
    )
    db.commit()


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def generate_code(length=SHORT_LENGTH):
    return ''.join(random.choices(ALPHABET, k=length))


def insert_url(code, original_url):
    db = get_db()
    db.execute(
        "INSERT INTO urls (code, original_url, created_at) VALUES (?, ?, ?)",
        (code, original_url, datetime.utcnow().isoformat()),
    )
    db.commit()


def find_url_by_original(original_url):
    db = get_db()
    cur = db.execute("SELECT * FROM urls WHERE original_url = ? LIMIT 1", (original_url,))
    return cur.fetchone()


def find_url_by_code(code):
    db = get_db()
    cur = db.execute("SELECT * FROM urls WHERE code = ? LIMIT 1", (code,))
    return cur.fetchone()


def increment_visits(code):
    db = get_db()
    db.execute("UPDATE urls SET visits = visits + 1 WHERE code = ?", (code,))
    db.commit()


@app.route("/", methods=["GET", "POST"])
def index():
    init_db()
    if request.method == "POST":
        original = request.form.get("original_url", "").strip()
        if not original:
            flash("Please provide a URL.", "error")
            return redirect(url_for("index"))
        # Basic validation: add scheme if missing
        if not (original.startswith("http://") or original.startswith("https://")):
            original = "http://" + original

        # Prevent making the app shorten its own short URLs
        if request.host in original:
            flash("Cannot shorten local URLs pointing to this host.", "error")
            return redirect(url_for("index"))

        # check if already exists
        existing = find_url_by_original(original)
        if existing:
            short_code = existing["code"]
            short_url = request.host_url + short_code
            return render_template("index.html", short_url=short_url, original=original)

        # generate unique code (tries up to 10 times)
        for _ in range(10):
            code = generate_code()
            if not find_url_by_code(code):
                insert_url(code, original)
                short_url = request.host_url + code
                return render_template("index.html", short_url=short_url, original=original)

        flash("Could not generate a unique short URL. Try again.", "error")
        return redirect(url_for("index"))

    return render_template("index.html")


@app.route("/<code>")
def redirect_code(code):
    init_db()
    row = find_url_by_code(code)
    if not row:
        return render_template("404.html"), 404
    increment_visits(code)
    return redirect(row["original_url"])


@app.route("/stats/<code>")
def stats(code):
    init_db()
    row = find_url_by_code(code)
    if not row:
        abort(404)
    return render_template("stats.html", row=row)


if __name__ == "__main__":
    # create DB if missing
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
