# Creative Project Plan — "Streak" (account-based Rock-Paper-Scissors arena)

**Author:** Nandish Desai — IS218, Building Web Applications (Fall 2026)
**Stage:** Plan review (research + decisions). No finished build is due at this stage.
**Research site:** _add your published research-site URL here_
**Repository:** _add this repo's URL here_
**Career research site (Portfolio Plan, cross-link):** _add later_

---

## 1. Problem, audience, and scope

**Problem.** A single-round browser game (my existing Rock-Paper-Scissors app) is fun once, but it forgets you the moment you close the tab. There is no account, no saved history, and no reason to come back. I want to turn it into a small, trustworthy web app that remembers each player and shows their progress over time.

**Audience.** NJIT students (and casual players) who want a quick two-minute brain break and enjoy seeing their stats and streaks improve. One primary reader: a classmate who plays a few rounds between classes and checks whether they're getting better.

**The one promise (required flow).**
Account access → a useful interaction → a saved result → a private dashboard → account maintenance.
Concretely: **register / log in → play a round → the round is saved to my account → a dashboard shows my win/loss/tie record and streak → I can update my display name or password and log out.**

**In scope:** accounts, playing rounds, saving every round, a personal stats dashboard, basic account maintenance, server-side security and persistence, meaningful tests.
**Out of scope (for now):** multiplayer, real-time play, leaderboards across users, social features, mobile app, payments.

---

## 2. Two concepts compared, and my choice

| | **Concept A — "Streak" (CHOSEN)** | **Concept B — "MedMatch" flashcard quiz** |
|---|---|---|
| What it is | Rock-Paper-Scissors upgraded with accounts, saved rounds, and a stats dashboard | A pharmacy-term flashcard quiz (brand ↔ generic drug names) with accounts and a mastery dashboard |
| Saved record | Each round (your move, computer move, outcome, time) | Each quiz attempt (question, your answer, correct?, time) |
| Why it fits me | I already have a working RPS prototype from RPS-001 — lowest risk, fastest to a real slice | Uses my pharmacy background, but needs a content set built from scratch and fact-checking |
| Main risk | Keeping it interesting beyond novelty | Sourcing/validating accurate drug data; bigger content job |

**Choice: Concept A, "Streak."** It reuses a prototype I've already built and tested, the win/lose/tie result is a natural "saved record," the dashboard (totals, win rate, streak) is obvious, and it leaves room for one genuinely uncertain creative experiment (below). Concept B is a good idea but front-loads a lot of content work that doesn't teach me more about the account→result→dashboard loop the assignment is really about.

---

## 3. Tech stack (and alternatives considered)

**Chosen stack**
- **Language:** Python 3.12
- **Web framework:** Flask + Jinja2 templates (already used in the RPS starter)
- **Persistence:** SQLite (single file database)
- **Auth & security:** server-side sessions; passwords stored **hashed** (never plaintext); server-side input validation; login required on private pages
- **Frontend:** HTML / CSS / vanilla JavaScript
- **Tests:** pytest (unit, integration) + Playwright (one end-to-end browser flow)
- **Quality/CI:** Black (format), Pylint (lint), GitHub Actions running the checks on each pull request
- **Hosting (later):** a free static-friendly Python host (e.g., Render)

**Alternatives and trade-offs**
- **Framework — Flask vs Django vs FastAPI.** Chose Flask: I already know it from RPS, it's lightweight, and it fits a small server-rendered app. Django is heavier than this needs; FastAPI shines for JSON APIs, not server-rendered pages.
- **Storage — SQLite vs Postgres vs a JSON file.** Chose SQLite: zero setup, one file, handles users + rounds easily. Postgres is overkill for one small app; a plain JSON file isn't safe for concurrent writes or real queries.
- **Auth — sessions + hashed passwords vs Flask-Login vs OAuth.** Chose sessions + hashed passwords: simplest way to actually learn the security concepts. I can add Flask-Login later if it helps; third-party OAuth adds setup I don't need yet.

---

## 4. Five user stories (with acceptance criteria)

1. **Register.** *As a new player, I want to create an account so my results are tied to me.*
   - AC: a unique username + password (minimum length) creates an account; duplicate usernames are rejected; the password is stored hashed, never in plaintext.
2. **Log in / out.** *As a returning player, I want to log in and out so only I see my history.*
   - AC: correct credentials start a session; wrong credentials show an error; logout ends the session; private pages redirect to login when logged out.
3. **Play & auto-save.** *As a player, I want each round saved automatically so I don't lose progress.*
   - AC: playing a round records my move, the computer move, the outcome, and a timestamp under my account; the round then appears in my history.
4. **Dashboard.** *As a player, I want a dashboard of my wins/losses/ties and recent games so I can track improvement.*
   - AC: shows totals, win rate, current streak, and my last N rounds; shows a friendly empty state when I have no games yet.
5. **Account maintenance.** *As a user, I want to change my display name or password and delete my account so I control my data.*
   - AC: changes require being logged in; a new password is re-hashed; deleting my account also removes my rounds; destructive actions ask for confirmation.

---

## 5. Architecture sketch

**Components and data flow**
```
Browser (HTML/CSS/JS templates)
        |  HTTP (forms, clicks)
        v
Flask app  ──►  routes:  /register  /login  /logout  /play  /dashboard  /account
        |                     |                 |
        |                     v                 v
        |            game logic (determine_winner)   opponent strategy (random | adaptive)
        |                     |
        v                     v
   SQLite database  ◄──  models:  User,  Round
```

**Data model**
- **User**(id, username, password_hash, display_name, created_at)
- **Round**(id, user_id → User, player_move, computer_move, outcome, created_at)

**Diagram:** see the research site for a cleaner version of this sketch.

---

## 6. Code architecture (SOLID + patterns, used only where they earn their place)

- **Separate the rules from the web layer.** `determine_winner(player, computer)` stays a pure function (reused from RPS-001) — the routes call it but don't contain the rules. (Single Responsibility.)
- **Separate persistence from presentation.** Models (User, Round) own the database; routes own request/response; templates own display.
- **Strategy pattern — where it actually solves a problem.** The computer's move comes from a small interface `choose_move(history)` with two implementations: `RandomStrategy` (fair, default) and `AdaptiveStrategy` (the experiment). This lets me swap behavior without touching the game loop. I will **not** add patterns anywhere they aren't needed — everything else stays plain functions and small modules.

---

## 7. Testing strategy (tied to acceptance criteria and risks)

- **Unit** — `determine_winner` across all nine move combinations (already written and **observed** passing in RPS-001); `AdaptiveStrategy` always returns a valid move.
- **Integration** — register → log in → play → round saved → dashboard shows it; wrong-password login is rejected; a private page redirects to login when logged out.
- **End-to-end (one)** — Playwright drives a real browser: register, play a round, see it on the dashboard, log out.
- **Boundary / invalid cases** — duplicate username, too-short password, empty/invalid move, playing while logged out.
- **Local vs CI** — fast unit + integration run locally and in CI; the browser test runs headless in CI (same pattern as RPS-001).

---

## 8. Code-quality checks

- **Black** for formatting, **Pylint** for linting, run through a `check.py` script and in **GitHub Actions** on every pull request.
- Optionally add a security check (e.g., `pip-audit`) later.
- **Rule:** checks must pass before a branch is merged; failures get fixed on the branch, not merged around.

---

## 9. Build and review sequence (first slice first)

1. **First working slice:** the existing RPS round rendering a result (already have this).
2. Add SQLite + the `User` model + register / login / logout.
3. Save each round to the database for the logged-in user.
4. Build the dashboard (totals, win rate, streak, recent rounds).
5. Add account maintenance (display name, password, delete).
6. **Creative experiment:** the adaptive opponent, behind a toggle, with a fairness cap.

**Open questions:** final hosting choice; raw `sqlite3` vs an ORM; how strong to make the adaptive opponent before it stops being fun.

---

## 10. The one uncertain creative experiment

**An adaptive "rival" opponent.** Instead of choosing randomly, the computer watches your recent moves and biases its choice to beat your most likely next move (a simple frequency / short-memory Markov approach). Research shows AI using Markov models of human play can win against a large majority of human opponents, so a capped version should feel noticeably "smart" without being unbeatable.

**Why it's uncertain:** it might feel unfair or frustrating, or be too weak to notice. I'll cap how often it adapts and playtest for a fun win band (roughly 45–55% player win rate), then get peer feedback. This is the piece most likely to change.

---

## Project record — Changed / Checked / Next

- **Changed:** Chose Concept A ("Streak"); defined the account→play→save→dashboard→account flow; named the stack; wrote five user stories; sketched the architecture and data model; defined the adaptive-opponent experiment; published a research site.
- **Checked:** RPS-001 game logic + tests — **observed** passing (carried over). Auth, saving, and dashboard tests — **planned** (not written yet). Adaptive-opponent fairness — **planned** (needs playtesting).
- **Next:** Open issues for each user story; get a classmate to review the research site and log feedback as GitHub issues; build the SQLite + accounts slice.
