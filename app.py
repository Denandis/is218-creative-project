"""Streak - account-based games (Rock-Paper-Scissors + a Tic-Tac-Toe mini-game).

Pages: landing -> sign up / log in -> hub -> RPS (easy/medium/hard) + history +
Tic-Tac-Toe + account. See PLAN.md (the SPEC).

Security: hashed passwords, login-required sessions, server-side validation,
per-user data isolation, and a per-play token so a repeated save does not
create a duplicate round.
"""

import os
import re
import uuid
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session

import db
import game

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_nav_user():
    uid = session.get("user_id")
    return {"nav_user": db.get_user(uid) if uid else None}


@app.route("/")
def landing():
    if "user_id" in session:
        return redirect(url_for("hub"))
    return render_template("landing.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        phone_raw = request.form.get("phone", "")
        phone = re.sub(r"\D", "", phone_raw)  # keep digits only
        password = request.form.get("password", "")
        display_name = request.form.get("display_name", "").strip() or "Player"
        errors = []
        if not (7 <= len(phone) <= 15):
            errors.append("Enter a valid phone number (practice data is fine).")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters.")
        if not errors:
            uid = db.create_user(phone, password, display_name)
            if uid is None:
                errors.append("That phone number is already registered.")
            else:
                session.clear()
                session["user_id"] = uid
                return redirect(url_for("hub"))
        return render_template("signup.html", errors=errors,
                               phone=phone_raw, display_name=display_name)
    return render_template("signup.html", errors=[], phone="", display_name="")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        phone = re.sub(r"\D", "", request.form.get("phone", ""))
        password = request.form.get("password", "")
        user = db.verify_user(phone, password)
        if user:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("hub"))
        return render_template("login.html", error="Wrong phone number or password.",
                               phone=request.form.get("phone", ""))
    return render_template("login.html", error=None, phone="")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


@app.route("/hub")
@login_required
def hub():
    uid = session["user_id"]
    return render_template("hub.html", user=db.get_user(uid), stats=db.stats_for_user(uid))


@app.route("/rps")
@login_required
def rps():
    uid = session["user_id"]
    diff = request.args.get("diff")
    if diff in game.DIFFICULTIES:
        session["difficulty"] = diff
    difficulty = session.get("difficulty", "medium")
    token = uuid.uuid4().hex
    session["play_token"] = token
    last = session.pop("last_result", None)
    return render_template("rps.html", user=db.get_user(uid),
                           stats=db.stats_for_user(uid), difficulty=difficulty,
                           token=token, last=last)


@app.route("/play", methods=["POST"])
@login_required
def play():
    uid = session["user_id"]
    move = request.form.get("move", "")
    token = request.form.get("token", "")
    difficulty = session.get("difficulty", "medium")
    if move not in game.MOVES:
        return redirect(url_for("rps"))
    # Idempotency: a repeated submit of the same token saves nothing.
    if not token or token != session.get("play_token"):
        return redirect(url_for("rps"))
    session["play_token"] = None

    history = db.player_moves_for_user(uid)
    computer = game.computer_move(difficulty, history)
    outcome = game.determine_winner(move, computer)
    db.save_round(uid, move, computer, outcome, difficulty)
    session["last_result"] = {"player": move, "computer": computer, "outcome": outcome}
    return redirect(url_for("rps"))


@app.route("/history")
@login_required
def history():
    uid = session["user_id"]
    return render_template("history.html", rounds=db.rounds_for_user(uid),
                           stats=db.stats_for_user(uid))


@app.route("/ttt")
@login_required
def ttt():
    return render_template("ttt.html")


@app.route("/account", methods=["GET", "POST"])
@login_required
def account():
    uid = session["user_id"]
    msg, errors = None, []
    if request.method == "POST":
        name = request.form.get("display_name", "").strip()
        new_pw = request.form.get("new_password", "")
        changed = []
        if name:
            db.update_display_name(uid, name)
            changed.append("display name")
        if new_pw:
            if len(new_pw) < 8:
                errors.append("New password must be at least 8 characters.")
            else:
                db.update_password(uid, new_pw)
                changed.append("password")
        if changed:
            msg = "Updated your " + " and ".join(changed) + "."
    return render_template("account.html", user=db.get_user(uid), msg=msg, errors=errors)


if __name__ == "__main__":
    db.init_db()
    app.run(debug=True)
