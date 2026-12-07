"""SQLite storage for Streak: users and RPS rounds.

Accounts sign up with a phone number (practice data) + password. Passwords are
stored HASHED (Werkzeug), never in plaintext. Every round is owned by a user_id
and every read is scoped to one user, so accounts cannot see each other's data.
"""

import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = "streak.db"


def get_conn(db_path=None):
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    conn = get_conn(db_path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            phone         TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            display_name  TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS rounds (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL,
            player_move   TEXT NOT NULL,
            computer_move TEXT NOT NULL,
            outcome       TEXT NOT NULL,
            difficulty    TEXT NOT NULL DEFAULT 'medium',
            created_at    TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """
    )
    conn.commit()
    conn.close()


# ---- users ----

def create_user(phone, password, display_name=None, db_path=None):
    """Create a user with a hashed password. Returns new id, or None if the
    phone number is already registered."""
    conn = get_conn(db_path)
    try:
        cur = conn.execute(
            "INSERT INTO users (phone, password_hash, display_name) VALUES (?, ?, ?)",
            (phone, generate_password_hash(password), display_name or "Player"),
        )
        conn.commit()
        return cur.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def verify_user(phone, password, db_path=None):
    conn = get_conn(db_path)
    row = conn.execute("SELECT * FROM users WHERE phone = ?", (phone,)).fetchone()
    conn.close()
    if row and check_password_hash(row["password_hash"], password):
        return dict(row)
    return None


def get_user(user_id, db_path=None):
    conn = get_conn(db_path)
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_display_name(user_id, name, db_path=None):
    conn = get_conn(db_path)
    conn.execute("UPDATE users SET display_name = ? WHERE id = ?", (name, user_id))
    conn.commit()
    conn.close()


def update_password(user_id, new_password, db_path=None):
    conn = get_conn(db_path)
    conn.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (generate_password_hash(new_password), user_id),
    )
    conn.commit()
    conn.close()


# ---- rounds ----

def save_round(user_id, player_move, computer_move, outcome, difficulty="medium", db_path=None):
    conn = get_conn(db_path)
    cur = conn.execute(
        "INSERT INTO rounds (user_id, player_move, computer_move, outcome, difficulty) "
        "VALUES (?, ?, ?, ?, ?)",
        (user_id, player_move, computer_move, outcome, difficulty),
    )
    conn.commit()
    rid = cur.lastrowid
    conn.close()
    return rid


def rounds_for_user(user_id, db_path=None):
    conn = get_conn(db_path)
    rows = conn.execute(
        "SELECT * FROM rounds WHERE user_id = ? ORDER BY id DESC", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def player_moves_for_user(user_id, db_path=None):
    conn = get_conn(db_path)
    rows = conn.execute(
        "SELECT player_move FROM rounds WHERE user_id = ? ORDER BY id ASC", (user_id,)
    ).fetchall()
    conn.close()
    return [r["player_move"] for r in rows]


def stats_for_user(user_id, db_path=None):
    rounds = rounds_for_user(user_id, db_path)
    wins = sum(1 for r in rounds if r["outcome"] == "win")
    losses = sum(1 for r in rounds if r["outcome"] == "lose")
    ties = sum(1 for r in rounds if r["outcome"] == "tie")
    total = len(rounds)
    win_rate = round(100 * wins / total) if total else 0
    streak = 0
    for r in rounds:
        if r["outcome"] == "win":
            streak += 1
        else:
            break
    return {"total": total, "wins": wins, "losses": losses, "ties": ties,
            "win_rate": win_rate, "streak": streak}
