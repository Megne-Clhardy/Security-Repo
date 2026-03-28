from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import timedelta
import time
import json
import os

app = Flask(__name__)
app.secret_key = "super_secret_key_change_this"
app.permanent_session_lifetime = timedelta(seconds=30)


def load_users():
    if not os.path.exists("users.json"):
        return {}

    with open("users.json", "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_users(users):
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4)


@app.before_request
def check_session_timeout():
    allowed_routes = ["login_page", "login", "register", "static"]

    if request.endpoint in allowed_routes:
        return

    if "user" in session:
        now = time.time()
        last_activity = session.get("last_activity", now)

        if now - last_activity > 30:
            session.clear()
            flash("Session expired after 30 seconds.")
            return redirect(url_for("login_page"))

        session["last_activity"] = now


@app.route("/")
def login_page():
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("All fields are required.")
            return redirect(url_for("register"))

        users = load_users()

        if username in users:
            flash("Username already exists.")
            return redirect(url_for("register"))

        users[username] = password
        save_users(users)

        flash("Registration successful. Please login.")
        return redirect(url_for("login_page"))

    return render_template("register.html")


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    if not username or not password:
        flash("All fields are required.")
        return redirect(url_for("login_page"))

    users = load_users()

    if username not in users or users[username] != password:
        flash("Invalid username or password.")
        return redirect(url_for("login_page"))

    session.permanent = True
    session["user"] = username
    session["last_activity"] = time.time()

    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        flash("Please login first.")
        return redirect(url_for("login_page"))

    return render_template("dashboard.html", user=session["user"])


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("login_page"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)