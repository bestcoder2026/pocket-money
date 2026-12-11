# Student Assignment & Deadline Tracker — Development Plan

## Top-Level Overview

Build a lightweight, single-user web app that lets students track assignments and deadlines.
No login system. No external APIs. Stack: Python Flask, SQLite, HTML, CSS, and vanilla JavaScript.

The UI uses a clean card-based layout with soft colors, rounded corners, and deadline status
badges (overdue = red, due today = yellow, upcoming = green, done = muted).

Subjects are selected from a dropdown of common subjects. Choosing "Other" reveals a free-text
input field (handled with a small JavaScript snippet).

---

## Sub-Tasks

---

### Sub-Task 1 — Project Scaffolding

**Intent**
Set up the folder structure, install dependencies, and create placeholder files so every
subsequent sub-task has a stable home to work in.

**Expected Outcomes**
- Folder structure matches the layout below.
- `requirements.txt` lists Flask.
- Running `python app.py` starts the server without errors (even with empty routes).

**Folder Structure**
```
assignment_tracker/
├── app.py
├── database.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── index.html
│   └── add.html
└── static/
    └── style.css
```

**Todo List**
- [ ] Create the `assignment_tracker/` root folder and all sub-folders.
- [ ] Create empty placeholder files: `app.py`, `database.py`, `requirements.txt`, all templates, `style.css`.
- [ ] Add `flask` to `requirements.txt`.
- [ ] Add a minimal Flask app to `app.py` (just `app = Flask(__name__)` and `app.run(debug=True)`).

**Relevant Context**
- No existing codebase — all files are new.

**Status** — `[ ] pending`

---

### Sub-Task 2 — Database Layer

**Intent**
Define the SQLite schema and write the helper functions that all Flask routes will call.
Keeping DB logic in `database.py` separates concerns and makes routes easier to read.

**Expected Outcomes**
- `tracker.db` is created automatically on first run.
- `assignments` table exists with correct columns.
- Helper functions cover: init, fetch all, insert, toggle complete, delete.

**Schema**
```
assignments
───────────────────────────────────────────────
id           INTEGER  PRIMARY KEY AUTOINCREMENT
title        TEXT     NOT NULL
subject      TEXT     NOT NULL
description  TEXT
due_date     TEXT     NOT NULL   (stored as YYYY-MM-DD)
is_done      INTEGER  DEFAULT 0  (0 = pending, 1 = done)
created_at   TEXT     DEFAULT CURRENT_TIMESTAMP
```

**Todo List**
- [ ] Write `get_db()` — opens a connection to `tracker.db` with `row_factory = sqlite3.Row`.
- [ ] Write `init_db()` — runs `CREATE TABLE IF NOT EXISTS` for the schema above.
- [ ] Write `get_all_assignments()` — returns all rows ordered by `due_date ASC`.
- [ ] Write `add_assignment(title, subject, description, due_date)` — inserts a row.
- [ ] Write `toggle_done(id)` — flips `is_done` between 0 and 1.
- [ ] Write `delete_assignment(id)` — removes a row by id.

**Relevant Context**
- Always use `?` parameter placeholders in SQL — never f-strings with user data.
- `due_date` stored as `YYYY-MM-DD` text so string comparison works for deadline logic.

**Status** — `[ ] pending`

---

### Sub-Task 3 — Flask Routes

**Intent**
Wire up all URL routes in `app.py`. Each route either renders a page or performs a data
action and redirects. This sub-task connects the database layer to the templates.

**Expected Outcomes**
- All five routes work correctly end-to-end (manual browser test).
- Redirecting after every POST prevents form re-submission on refresh.

**Routes**
| Method | URL | Action |
|--------|-----|--------|
| GET | `/` | Fetch all assignments, pass today's date, render `index.html` |
| GET | `/add` | Render `add.html` (empty form) |
| POST | `/add` | Read form data, call `add_assignment()`, redirect to `/` |
| POST | `/complete/<int:id>` | Call `toggle_done(id)`, redirect to `/` |
| POST | `/delete/<int:id>` | Call `delete_assignment(id)`, redirect to `/` |

**Todo List**
- [ ] Import Flask helpers and database functions at the top of `app.py`.
- [ ] Call `init_db()` inside `with app.app_context()` so the DB is ready on startup.
- [ ] Implement the `index` route — pass `assignments` list and `today` string to template.
- [ ] Implement `add_form` (GET `/add`) and `add_assignment` (POST `/add`) routes.
- [ ] Implement `toggle_complete` route — read current `is_done`, flip it, save.
- [ ] Implement `delete_assignment` route.

**Relevant Context**
- `today = date.today().isoformat()` produces `YYYY-MM-DD` for deadline comparison in templates.
- Use `request.form.get("description", "")` for optional fields to avoid KeyError.

**Status** — `[ ] pending`

---

### Sub-Task 4 — HTML Templates

**Intent**
Build the three templates that make up the UI. `base.html` holds the shared shell
(head, nav, footer). `index.html` and `add.html` extend it. Jinja2 handles dynamic data.

**Expected Outcomes**
- `index.html` displays all assignments as cards with correct status badges.
- Overdue cards are visually distinct (red badge), due-today cards show a yellow badge,
  completed cards are muted/strikethrough.
- `add.html` shows a form with: title input, subject dropdown (with "Other" option),
  description textarea, due-date date picker, and a submit button.
- All forms use correct `method` and `action` attributes.

**Todo List**
- [ ] Build `base.html` — HTML5 boilerplate, link to `style.css`, `{% block content %}` slot.
- [ ] Build `index.html`:
  - [ ] "Add Assignment" button linking to `/add`.
  - [ ] `{% for a in assignments %}` loop rendering one card per assignment.
  - [ ] Each card shows: title, subject, description, due date, status badge.
  - [ ] Status badge logic: `is_done` → "Done"; `due_date < today` → "Overdue"; `due_date == today` → "Due Today"; else → "Upcoming".
  - [ ] "Mark Done" / "Undo" toggle form button (POST to `/complete/<id>`).
  - [ ] "Delete" form button (POST to `/delete/<id>`).
  - [ ] Empty-state message when no assignments exist.
- [ ] Build `add.html`:
  - [ ] Title text input (required).
  - [ ] Subject `<select>` with common subjects + "Other" option.
  - [ ] Hidden text input for custom subject, revealed by JavaScript when "Other" is selected.
  - [ ] Description textarea (optional).
  - [ ] Due-date `<input type="date">` (required).
  - [ ] Submit and Cancel buttons.

**Relevant Context**
- Badge CSS classes: `.badge-done`, `.badge-overdue`, `.badge-today`, `.badge-upcoming`.
- The subject "Other" reveal is handled in Sub-Task 5 with inline JavaScript.

**Status** — `[ ] pending`

---

### Sub-Task 5 — CSS Styling & JavaScript

**Intent**
Style the app to be clean and attractive with the card-based layout. Add the small
JavaScript snippet that shows/hides the custom subject text field.

**Expected Outcomes**
- App looks polished: soft background color, white cards, rounded corners, subtle shadows.
- Deadline status badges are color-coded (red, yellow, green, gray).
- Completed assignment cards are visually muted (reduced opacity, strikethrough title).
- Selecting "Other" in the subject dropdown reveals a text input without a page reload.
- App is usable on a standard desktop browser width (no mobile responsiveness required).

**Todo List**
- [ ] Style global layout: body background, centered max-width container, font family.
- [ ] Style the nav/header bar with the app title.
- [ ] Style assignment cards: white background, border-radius, box-shadow, padding, margin.
- [ ] Style deadline status badges: pill shape, correct background colors per status.
- [ ] Style the `.done` card state: muted opacity, title strikethrough.
- [ ] Style the Add Assignment form: clean input fields, full-width layout, button styles.
- [ ] Style action buttons: "Mark Done" in green, "Delete" in red, "Add Assignment" in blue.
- [ ] Add JavaScript: listen for `change` on the subject `<select>`; toggle visibility of the
  custom subject `<input>` when "Other" is selected; set the `name` attribute so only the
  correct value is submitted.

**Relevant Context**
- No CSS frameworks — plain CSS only to keep the project lightweight.
- JavaScript goes in a `<script>` block at the bottom of `add.html` — no separate JS file needed.

**Status** — `[ ] pending`

---

## Implementation Order

```
Sub-Task 1 → Sub-Task 2 → Sub-Task 3 → Sub-Task 4 → Sub-Task 5
Scaffolding   Database      Routes        Templates     Styling + JS
```

Each sub-task depends on the previous one being complete before starting.
