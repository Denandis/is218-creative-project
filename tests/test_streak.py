"""Tests for Streak — including the four checks this checkpoint asks for:
a wrong password, a second user's access (isolation), an expired/missing session,
and a repeated save of the same result (idempotency).

Run from the project root:  pytest -q
"""

import re
import app as web
import db
import game


def make_client(tmp_path, monkeypatch):
    path = str(tmp_path / "test.db")
    monkeypatch.setattr(db, "DB_PATH", path)
    db.init_db()
    web.app.config.update(TESTING=True)
    web.app.secret_key = "test-secret"
    return web.app.test_client()


def signup(client, phone, password, name="Player"):
    return client.post("/signup",
                       data={"phone": phone, "password": password, "display_name": name},
                       follow_redirects=True)


def token_from_rps(client):
    html = client.get("/rps").get_data(as_text=True)
    return re.search(r'name="token" value="([0-9a-f]+)"', html).group(1)


# ---- core game rules (RPS-001) + difficulty ----

def test_determine_winner():
    assert game.determine_winner("rock", "scissors") == "win"
    assert game.determine_winner("rock", "paper") == "lose"
    assert game.determine_winner("rock", "rock") == "tie"


def test_computer_move_is_always_valid():
    for diff in game.DIFFICULTIES:
        assert game.computer_move(diff, ["rock", "rock", "paper"]) in game.MOVES


# ---- required check 1: a wrong password ----

def test_wrong_password_is_rejected(tmp_path, monkeypatch):
    c = make_client(tmp_path, monkeypatch)
    signup(c, "5550100", "password123")
    c.get("/logout")
    resp = c.post("/login", data={"phone": "5550100", "password": "WRONG"},
                  follow_redirects=True)
    assert b"Wrong phone number or password" in resp.data
    assert c.get("/hub").status_code in (301, 302)   # no access


# ---- required check 2: a second user's access (isolation) ----

def test_second_user_cannot_see_first_users_records(tmp_path, monkeypatch):
    c = make_client(tmp_path, monkeypatch)
    signup(c, "5550100", "password123")
    c.post("/play", data={"move": "rock", "token": token_from_rps(c)}, follow_redirects=True)
    c.get("/logout")
    signup(c, "5550200", "password123")
    alice = db.verify_user("5550100", "password123")
    bob = db.verify_user("5550200", "password123")
    assert len(db.rounds_for_user(alice["id"])) == 1
    assert db.rounds_for_user(bob["id"]) == []


# ---- required check 3: an expired / missing session ----

def test_missing_session_redirects_to_login(tmp_path, monkeypatch):
    c = make_client(tmp_path, monkeypatch)
    resp = c.get("/hub")
    assert resp.status_code in (301, 302)
    assert "/login" in resp.headers.get("Location", "")


# ---- required check 4: a repeated request to save the same result ----

def test_repeated_save_is_idempotent(tmp_path, monkeypatch):
    c = make_client(tmp_path, monkeypatch)
    signup(c, "5550100", "password123")
    tok = token_from_rps(c)
    c.post("/play", data={"move": "rock", "token": tok}, follow_redirects=True)
    c.post("/play", data={"move": "rock", "token": tok}, follow_redirects=True)
    alice = db.verify_user("5550100", "password123")
    assert len(db.rounds_for_user(alice["id"])) == 1


# ---- account updates ----

def test_update_display_name_and_password(tmp_path, monkeypatch):
    c = make_client(tmp_path, monkeypatch)
    signup(c, "5550100", "password123")
    c.post("/account", data={"display_name": "Ace", "new_password": "newpass123"},
           follow_redirects=True)
    assert db.verify_user("5550100", "newpass123") is not None       # new works
    assert db.verify_user("5550100", "password123") is None          # old fails
    assert db.verify_user("5550100", "newpass123")["display_name"] == "Ace"
