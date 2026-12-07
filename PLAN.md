# Creative Project Plan — "Streak" (account-based Rock-Paper-Scissors arena)

**Author:** Nandish Desai — IS218, Building Web Applications (Fall 2026)
**Stage:** Plan review (research + decisions). No finished build is due at this stage.
**Research site:** https://denandis.github.io/is218-creative-project/
**Repository:** https://github.com/denandis/is218-creative-project
**Career research site (Portfolio Plan, cross-link):** https://denandis.github.io/is218-portfolio/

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

**Server protection (where the data goes + how it's kept safe).** All game data lives in the server-side SQLite file — the browser never holds it. Passwords are stored **hashed** (Werkzeug `generate_password_hash`), never in plaintext. Private pages (play, dashboard, account) require a logged-in **session**; a logged-out request is redirected to login. Every input is **validated on the server** (a valid move only; username/password rules), so the form is never trusted. Every query is scoped to the logged-in user (`WHERE user_id = me`), so one account can never read another's rounds. Logout clears the session, and no real personal information is collected.

---

## 4. Five user stories (with acceptance criteria)

1. **Register.** *As a new player, I want to create an account so my results are tied to me.*
   - AC: a unique username + password (minimum length) creates an account; duplicate usernames are rejected; the password is stored hashed, never in plaintext.
2. **Log in / out.** *As a returning player, I want to log in and out so only I see my history.*
   - AC: correct credentials start a session; wrong credentials show an error; logout ends the session; private pages redirect to login when logged out.
3. **Play & auto-save.** *As a player, I want each round saved automatically so I don't lose progress.*
   - AC: playing a round records my move, the computer move, the outcome, and a timestamp under my account; the round then appears in my history.
4. **Dashboard (my data only).** *As a player, I want a dashboard of my wins/losses/ties and recent games so I can track improvement — and I must only ever see my own games.*
   - AC: shows totals, win rate, current streak, and my last N rounds, filtered to my account only (a second account, e.g. bob, never appears in alice's dashboard); shows a friendly empty state when I have no games yet.
5. **Account maintenance.** *As a user, I want to change my display name or password and delete my account so I control my data.*
   - AC: changes require being logged in; a new password is re-hashed; deleting my account also removes my rounds; destructive actions ask for confirmation.

**Small, sliceable stories (an AI assistant reviewed my research and suggested breaking the work into thin slices; I chose the scope — Streak — myself):**
- As **alice**, after I log in I see only my own past rounds (never bob's).
- As a user, I can log out and my session ends.
- As a user, I can change my display name.

Each is small enough to build and test on its own.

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
- **Strategy pattern vs a simpler if/else (compared).** The computer's move comes from a small interface `choose_move(history)` with two implementations: `RandomStrategy` (fair, default) and `AdaptiveStrategy` (the experiment). **The simpler option** is one function with `if adaptive: ... else: ...`. For just two opponents that if/else is honestly fine and shorter. I lean to the Strategy pattern only because the experiment needs to **test each opponent on its own** and I might add a third opponent later; if neither of those holds, I'll collapse it back to the simpler if/else. Everywhere else stays plain functions — no patterns for show.

---

## 7. Testing strategy (tied to acceptance criteria and risks)

- **Account isolation (the first test I write).** Create two accounts, alice and bob; save a round for each; assert alice's history contains only alice's round and bob's contains only bob's — neither can see the other's data. This is the first slice's acceptance test.
- **Unit** — `determine_winner` across all nine move combinations (already written and **observed** passing in RPS-001); `AdaptiveStrategy` always returns a valid move.
- **Experiment measurement** — a small test/script feeds one fixed list of player moves to the random opponent and to the adaptive opponent and reports each one's win rate, so the section-10 comparison is repeatable, not a guess.
- **Integration** — register → log in → play → round saved → dashboard shows it; wrong-password login is rejected; a private page redirects to login when logged out.
- **End-to-end (one)** — Playwright drives a real browser: register, play a round, see it on the dashboard, log out.
- **Boundary / invalid cases** — duplicate username, too-short password, empty/invalid move, playing while logged out.
- **Local vs CI** — fast unit + integration run locally and in CI; the browser test runs headless in CI (same pattern as RPS-001).
- **Keyboard check (planned).** I can reach the Rock / Paper / Scissors buttons with the Tab key and play a round by pressing Enter, with a visible focus outline — tested by hand, no mouse.
- **Phone check (planned).** The page is single-column with tap-sized buttons; I'll open the live app on my phone and play a round.
- **Privacy (planned).** Passwords hashed (never plaintext); each account sees only its own history (the isolation test); logout ends the session; no real personal info collected.
- **One useful measure + the tool (planned — I only need to plan it).** Measure the **adaptive opponent's win rate vs the random opponent** on one fixed list of player moves, using a small **pytest / Python script** (a short counting loop). **What I expect to see:** on patterned input the adaptive opponent's win rate is clearly higher than random's; on truly random input they're about the same (~⅓).

---

## 8. Code-quality checks

- **Black** for formatting, **Pylint** for linting, run through a `check.py` script and in **GitHub Actions** on every pull request.
- Optionally add a security check (e.g., `pip-audit`) later.
- **Rule:** checks must pass before a branch is merged; failures get fixed on the branch, not merged around.

---

## 9. Build and review sequence (first slice first)

**First slice — prove account isolation (what I'll demo first).** Two demo accounts, **alice** and **bob**, can each register, log in, play one round, and each sees **only their own history** — alice never sees bob's rounds and vice-versa. I build and prove this first, because saving a result *and keeping each account's data private* is the heart of the account → saved result → dashboard promise.

Then, in order:
1. SQLite + `User` model + register / login / logout, with each round saved under the logged-in user's id.
2. **Prove isolation:** log in as alice and play a round; log in as bob and play a round; confirm each dashboard shows only its own rounds (manual check **plus** the automated isolation test in section 7).
3. Dashboard (totals, win rate, streak, recent rounds) that reads only `WHERE user_id = me`.
4. Account maintenance (display name, password, delete — deleting also removes that user's rounds).
5. Carry over the existing RPS round logic as the game itself.
6. **Creative experiment:** the adaptive opponent, with the measured random-vs-adaptive comparison (section 10).

**Open questions:** final hosting choice; raw `sqlite3` vs an ORM; how strong to make the adaptive opponent before it stops being fun.

---

## 10. The one uncertain creative experiment (measurable)

**An adaptive "rival" opponent.** Instead of choosing randomly, the computer watches the player's recent moves and biases its choice to beat the most likely next move (a simple frequency / short-memory Markov approach). Research shows AI using Markov models of human play can win against a large majority of human opponents, so a capped version should feel noticeably "smart" without being unbeatable.

**How I measure it (the experiment).** A fair A/B comparison: I take **one fixed list of player moves** (for example a saved sequence of 100 moves, mixing random and patterned play) and play that **same list** against two opponents — the **random** opponent and the **adaptive** opponent. I measure **one number — the computer's win rate** (rounds the computer wins ÷ rounds played) — for each opponent, and compare. Because both runs use the exact same player-move list, the opponent is the only thing that changes, which is what makes it a fair test.

**Prediction:** on patterned input the adaptive opponent's win rate is clearly higher than random; on truly random input they're about the same (~⅓). The measured win-rate gap is the experiment's result.

**Why it's uncertain:** the adaptive opponent might barely beat random (too weak to notice) or beat the player so often it feels unfair. The win-rate number tells me which, and I'll tune a fairness cap toward a fun band (roughly 45–55% *player* win rate), then get peer feedback. This is the piece most likely to change.

---

## Project record — Changed / Checked / Next

- **Changed (SPEC update):** Added a clear **server-protection** plan (hashed passwords, login-required sessions, server-side validation, per-user data isolation, no real PII), a **Strategy-pattern-vs-simpler-if/else** comparison, three **small sliceable user stories**, and a plan for a **keyboard check, a phone check, privacy, and one measurement** (adaptive-vs-random win rate via a pytest script). (Earlier revision: first slice proves account isolation; adaptive experiment made measurable. Original: chose Concept A, defined the account→play→save→dashboard→account flow, named the stack, wrote the user stories, sketched the architecture, published the research site.)
- **Checked:** RPS-001 game logic + tests — **observed** passing (carried over). Account-isolation, auth, saving, dashboard, keyboard, and phone checks — **planned**. The adaptive-vs-random win-rate measurement — **planned** (method and expected result defined). *(Tests stay marked planned until I run them.)*
- **Next:** Ask a real classmate to review this SPEC, link their feedback as a GitHub issue, and record what I revised; then build the first slice (accounts + per-user rounds) with the account-isolation test, and run the win-rate measurement.
