# Lumen — Learning Application

A full-stack learning platform built for a course assignment. Learners register,
log in, work through text/video/mixed lessons, take quizzes, and every
interaction is tracked as clickstream data in the database.

**Stack:** Flask (Python) + SQLite + vanilla HTML/CSS/JS, with JWT authentication.
Everything — backend API and frontend pages — runs from a single Flask app, so
there's nothing else to install or configure to see it working.

---

## Assignment Requirements Checklist

| Requirement | Status | Where |
|---|---|---|
| User registration | ✅ | `POST /api/register`, `templates/register.html` |
| User login | ✅ | `POST /api/login`, `templates/login.html`, JWT-based |
| Display learning content (text, video, quizzes, combination) | ✅ | 3 content types seeded: `text`, `video`, `mixed`; `templates/lesson.html`, `video.html`, `quiz.html` |
| Track every user interaction (clickstream) | ✅ | 9 event types, see [Clickstream Tracking](#clickstream-tracking) |
| Store clickstream data in a database | ✅ | `clickstream_events` table in SQLite |
| Standalone web application | ✅ | Single `python app.py` command runs the whole app |
| Use Git for version control | ✅ | See [Git Commit History](#git-commit-history) |

---

## Setup Instructions

**Requirements:** Python 3.9+

```bash
# 1. Move into the project folder
cd learning-app

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Load sample lessons and quiz questions (safe to re-run - won't duplicate data)
python seed_data.py

# 5. Start the server
python app.py
```

Open **http://127.0.0.1:5000** in your browser. It redirects to `/login`.

1. Click "Register here", create an account
2. Log in
3. Work through the 3 sample lessons (text → video → mixed) on the dashboard
4. Take each quiz
5. Log out

Every step above generates clickstream rows. To inspect them directly:
```bash
sqlite3 database/learning_app.db "SELECT event_type, user_id, page_url, timestamp FROM clickstream_events ORDER BY id DESC LIMIT 20;"
```

**To reset the database completely:**
```bash
rm database/learning_app.db
python seed_data.py
```

---

## Project Structure

```
learning-app/
├── app.py                    # Flask app factory, registers all blueprints
├── config.py                 # Secret key, DB path, JWT expiry - all in one place
├── seed_data.py               # Populates sample lessons + quizzes (idempotent)
├── requirements.txt
├── .gitignore
│
├── database/
│   ├── schema.sql             # All table definitions (users, content, quizzes,
│   │                           #   quiz_attempts, clickstream_events)
│   └── db.py                  # get_db_connection() + init_db() helpers
│
├── models/                    # Database access layer (one file per table group)
│   ├── user.py                 # create_user, get_user_by_email, verify_password
│   ├── content.py               # get_all_content, get_content_by_id
│   ├── quiz.py                  # get_quizzes_by_content, save_attempt
│   └── clickstream.py           # log_event, get_all_events
│
├── routes/                    # Flask blueprints (API + page routes)
│   ├── auth_routes.py           # /api/register, /api/login
│   ├── content_routes.py        # /api/lessons, /api/lessons/<id>
│   ├── quiz_routes.py           # /api/quizzes/<id>, /api/quizzes/submit
│   ├── tracking_routes.py       # /api/track
│   └── pages_routes.py          # /login, /register, /dashboard, /lesson/<id>, etc.
│
├── utils/
│   └── auth.py                # JWT generate_token/decode_token + @token_required decorator
│
├── templates/                 # Jinja2 HTML pages
│   ├── base.html                # Shared <head>, fonts, script includes
│   ├── _navbar.html             # Shared navbar (logged-in name + logout button)
│   ├── login.html / register.html
│   ├── dashboard.html           # Numbered lesson list
│   ├── lesson.html              # Text / mixed content
│   ├── video.html               # Video-only lessons
│   └── quiz.html
│
└── static/
    ├── css/style.css           # One shared stylesheet
    └── js/
        ├── api.js               # fetch() wrapper: attaches JWT, handles errors/401
        ├── auth-guard.js        # Protects pages, wires up logout
        ├── tracker.js           # Clickstream: trackEvent(), auto page_visit/button_click
        ├── login.js / register.js
        ├── dashboard.js
        ├── lesson.js / video.js
        └── quiz.js
```

---

## API Documentation

All endpoints prefixed `/api/`. Protected endpoints require:
```
Authorization: Bearer <token>
```
(token comes from `/api/login`)

### `POST /api/register`
Registers a new user.

Request body:
```json
{ "name": "Alice", "email": "alice@example.com", "password": "secret123" }
```
| Status | Meaning |
|---|---|
| 201 | Created — returns `{ "message": "...", "user_id": 1 }` |
| 400 | Missing field, or password under 6 characters |
| 409 | Email already registered |

### `POST /api/login`
Logs in and returns a JWT (valid 24 hours).

Request body:
```json
{ "email": "alice@example.com", "password": "secret123" }
```
Response `200`:
```json
{
  "message": "Login successful",
  "token": "<jwt>",
  "user": { "id": 1, "name": "Alice", "email": "alice@example.com" }
}
```
`401` if email/password don't match (deliberately doesn't reveal which one is wrong).

### `GET /api/lessons` 🔒
Returns all lessons, ordered by `order_index`.
```json
[
  { "id": 1, "title": "Introduction to Python", "type": "text", "body_text": "...", "video_url": null, "order_index": 1 },
  { "id": 2, "title": "Variables and Data Types", "type": "video", "body_text": null, "video_url": "https://...mp4", "order_index": 2 }
]
```

### `GET /api/lessons/<id>` 🔒
Returns one lesson. `404` if it doesn't exist.

### `GET /api/quizzes/<content_id>` 🔒
Returns quiz questions for a lesson. **`correct_option` is stripped from the
response** so the answer can't be read from the API.
```json
[{ "id": 1, "content_id": 1, "question": "...", "option_a": "...", "option_b": "...", "option_c": "...", "option_d": "..." }]
```

### `POST /api/quizzes/submit` 🔒
Grades an answer server-side (never trusts the client) and records the attempt.

Request body:
```json
{ "quiz_id": 1, "selected_option": "b" }
```
Response `200`:
```json
{ "is_correct": true, "correct_option": "b" }
```

### `POST /api/track`
Logs one clickstream event. **Does not require auth** (some events, like viewing
the login page, happen before a user is logged in) — but if a valid token is
present, the event is still linked to that `user_id`.

Request body:
```json
{
  "session_id": "sess_abc123",
  "event_type": "video_play",
  "element_id": "lesson-video",
  "page_url": "/video/2",
  "metadata": { "lesson_id": 2, "time": 0 }
}
```
Response `201`: `{ "status": "logged" }`

### `GET /api/health`
Returns `{ "status": "ok" }`. Useful to confirm the server is up.

---

## Clickstream Tracking

Every event funnels through one JS function, `trackEvent(eventType, elementId, metadata)`
in `static/js/tracker.js`, which posts to `/api/track`.

| Event Type | Fired from | When |
|---|---|---|
| `login` | `login.js` | Right after a successful login |
| `logout` | `auth-guard.js` | When "Log out" is clicked, before the token is cleared |
| `page_visit` | `tracker.js` | Automatically, on every page load |
| `button_click` | `tracker.js` | Automatically, for any element with `data-track="..."` |
| `video_play` | `video.js`, `lesson.js` | Native `<video>` `play` event |
| `video_pause` | `video.js`, `lesson.js` | Native `<video>` `pause` event |
| `quiz_start` | `quiz.js` | When the quiz page loads its questions |
| `quiz_submit` | `quiz.js` | Every time a single question is answered |
| `quiz_score` | `quiz.js` | Once, after the last question is answered — includes `correct`/`total`/`percentage` |

Each row in `clickstream_events` stores:
- **User ID** (`user_id`) — read from the JWT automatically
- **Event Type** (`event_type`)
- **Timestamp** (`timestamp`) — auto-filled by SQLite
- **Page Name** (`page_url`) — e.g. `/dashboard`, `/lesson/2`
- **Additional Details** (`metadata`) — JSON string, e.g. `{"quiz_id": 3, "correct": true}`

To track a brand-new button, no JS is needed: `<button data-track="my-button">...</button>`.

---

## Git Commit History

The project was committed in small, logical steps rather than one large commit,
so the history itself documents how the app was built:

```
chore: initialize project config and dependencies
feat: add SQLite schema and database connection helper
feat: add JWT token generation and auth decorator
feat: add user registration and login API endpoints
feat: add lesson content API endpoints
feat: add quiz API endpoints with server-side grading
feat: add clickstream event logging API
feat: wire up Flask app factory and sample data seed script
feat: add page routes and shared frontend layout/styles
feat: add login and register pages with JWT session handling
feat: add dashboard with numbered lesson progress rail
feat: add lesson and video pages with next-lesson navigation
feat: add quiz page with per-question grading and feedback
feat: implement clickstream tracker (page_visit, button_click auto-tracking)
docs: add README with setup instructions and API documentation
```

Run `git log --oneline` in the project to see this directly. If you're
continuing this project, keep following the same pattern: one commit per
feature or fix, with a `type: short description` message (`feat`, `fix`,
`docs`, `chore`, `refactor`).

---

## Design Notes & Known Simplifications

These are deliberate simplifications appropriate for a course assignment, not
oversights — worth knowing if you extend the project:

- **Client-side route protection.** Page routes (`/dashboard`, `/lesson/<id>`, etc.)
  don't check login server-side; `auth-guard.js` checks the saved token in the
  browser and redirects if missing. All *data* (via `/api/...`) is still
  protected server-side by `@token_required` regardless.
- **SQLite, not a full production database.** Perfect for a single-user student
  project; a real multi-user deployment would move to PostgreSQL/MySQL.
- **No token refresh.** JWTs expire after 24 hours (`config.py`); after that,
  the user is redirected to log in again rather than silently refreshed.
- **`debug=True`** in `app.py` is for local development only — turn it off
  before any real deployment.
