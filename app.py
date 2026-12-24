import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_login import LoginManager, UserMixin, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash


class User(UserMixin):
    def __init__(self, row):
        self.id, self.username = row[:2]


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY"),
        DATABASE=Path(app.instance_path) / "users.db",
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("HTTPS_ONLY") == "1",
        MAX_CONTENT_LENGTH=16384,
    )
    app.config.update(config or {})
    if not app.secret_key:
        raise RuntimeError("Set SECRET_KEY before starting Othello")
    CSRFProtect(app)
    manager = LoginManager(app)
    manager.login_view = "login"
    database = app.config["DATABASE"]
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(database)) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, username TEXT UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL)""")

    @manager.user_loader
    def load_user(user_id):
        with closing(sqlite3.connect(database)) as db:
            row = db.execute("SELECT id, username FROM users WHERE id=?", (user_id,)).fetchone()
            return User(row) if row else None

    @app.get("/")
    @login_required
    def home():
        return render_template("page.html", title="Welcome")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            if not re.fullmatch(r"[a-zA-Z0-9_]{3,32}", name):
                flash("Use 3–32 letters (A–Z), digits or underscores.")
            elif not 12 <= len(password) <= 128:
                flash("Use a password of 12–128 characters.")
            else:
                try:
                    with closing(sqlite3.connect(database)) as db, db:
                        db.execute("INSERT INTO users(username,password_hash) VALUES (?,?)",
                                   (name, generate_password_hash(password)))
                except sqlite3.IntegrityError:
                    flash("That username is taken.")
                else:
                    flash("Account created. Sign in to continue.")
                    return redirect(url_for("login"))
        return render_template("page.html", title="Create account", register=True)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            with closing(sqlite3.connect(database)) as db:
                row = db.execute("SELECT id,username,password_hash FROM users WHERE username=?",
                                 (request.form.get("username", "").strip(),)).fetchone()
            if row and check_password_hash(row[2], request.form.get("password", "")):
                session.clear()
                login_user(User(row))
                return redirect(url_for("home"))
            flash("Incorrect username or password.")
        return render_template("page.html", title="Sign in")

    @app.post("/logout")
    @login_required
    def logout():
        logout_user()
        session.clear()
        return redirect(url_for("login"))

    return app
