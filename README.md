# Streak ⚡ — account-based Rock-Paper-Scissors (IS218 Creative Project)

A small web game: sign up with a phone number, play Rock-Paper-Scissors against a
rival that learns your moves (**Easy / Medium / Hard**), and track your **private**
win history and streak. Plus a bonus **Tic-Tac-Toe** mini-game.

- **Research notebook / SPEC:** https://denandis.github.io/is218-creative-project/ · full plan in [PLAN.md](PLAN.md)
- **Career research site:** https://denandis.github.io/is218-portfolio/

## Setup — run it yourself

Requires Python 3.10+.

```bash
git clone https://github.com/denandis/is218-creative-project.git
cd is218-creative-project
python3 -m venv .venv
source .venv/bin/activate         # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open **http://localhost:5000**, sign up with any phone number + password, and
play. Stop the server with **Ctrl + C**.

## Run the tests

```bash
pytest -q
```

7 tests cover: the RPS rules, a wrong password, a second user's isolation, an
expired/missing session, a repeated save (idempotency), and account updates.

## Run the experiment

```bash
python experiment.py
```

Measures the adaptive opponent's win rate vs a random opponent on the same move list.

## What's inside

| File | Does |
|---|---|
| `app.py` | Flask routes: landing, signup/login, hub, RPS, history, account, Tic-Tac-Toe |
| `game.py` | RPS rules + opponents (random / adaptive) with Easy/Medium/Hard |
| `db.py` | SQLite storage (users, rounds); hashed passwords; per-user isolation |
| `templates/` | the pages |
| `tests/test_streak.py` | the automated checks |
| `experiment.py` | the adaptive-vs-random measurement |

## Automated checks (CI)

GitHub Actions runs the test suite on every push — see
`.github/workflows/tests.yml` and the repo's **Actions** tab.
