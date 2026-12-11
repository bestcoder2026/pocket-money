from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import date
from database import (
    init_db, get_all_assignments, get_assignment,
    add_assignment, update_assignment, toggle_done,
    delete_assignment, get_stats, SUBJECTS
)

app = Flask(__name__)
app.secret_key = "tracker-secret-key"  # needed for flash messages

# Initialise the database when the app starts
with app.app_context():
    init_db()


# ── Homepage ────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    assignments = get_all_assignments()
    stats = get_stats()
    today = date.today().isoformat()          # "YYYY-MM-DD" for Jinja comparison
    return render_template(
        "index.html",
        assignments=assignments,
        stats=stats,
        today=today,
    )


# ── Add Assignment ───────────────────────────────────────────────────────────
@app.route("/add", methods=["GET"])
def add_form():
    today = date.today().isoformat()
    return render_template("add.html", subjects=SUBJECTS, today=today)


@app.route("/add", methods=["POST"])
def add():
    title       = request.form.get("title", "").strip()
    subject_sel = request.form.get("subject", "")
    subject_txt = request.form.get("subject_other", "").strip()
    description = request.form.get("description", "").strip()
    due_date    = request.form.get("due_date", "")

    # Use the custom text if "Other" was selected
    subject = subject_txt if subject_sel == "Other" else subject_sel

    if not title or not subject or not due_date:
        flash("Title, subject, and due date are required.", "error")
        return redirect(url_for("add_form"))

    add_assignment(title, subject, description, due_date)
    flash(f'Assignment "{title}" added successfully!', "success")
    return redirect(url_for("index"))


# ── Edit Assignment ──────────────────────────────────────────────────────────
@app.route("/edit/<int:id>", methods=["GET"])
def edit_form(id):
    assignment = get_assignment(id)
    if not assignment:
        flash("Assignment not found.", "error")
        return redirect(url_for("index"))

    # Pre-select "Other" if the subject isn't in the standard list
    subject_in_list = assignment["subject"] in SUBJECTS
    return render_template(
        "edit.html",
        a=assignment,
        subjects=SUBJECTS,
        subject_in_list=subject_in_list,
    )


@app.route("/edit/<int:id>", methods=["POST"])
def edit(id):
    title       = request.form.get("title", "").strip()
    subject_sel = request.form.get("subject", "")
    subject_txt = request.form.get("subject_other", "").strip()
    description = request.form.get("description", "").strip()
    due_date    = request.form.get("due_date", "")

    subject = subject_txt if subject_sel == "Other" else subject_sel

    if not title or not subject or not due_date:
        flash("Title, subject, and due date are required.", "error")
        return redirect(url_for("edit_form", id=id))

    update_assignment(id, title, subject, description, due_date)
    flash(f'Assignment "{title}" updated successfully!', "success")
    return redirect(url_for("index"))


# ── Toggle Complete ──────────────────────────────────────────────────────────
@app.route("/complete/<int:id>", methods=["POST"])
def complete(id):
    toggle_done(id)
    return redirect(url_for("index"))


# ── Delete Assignment ────────────────────────────────────────────────────────
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    assignment = get_assignment(id)
    if assignment:
        delete_assignment(id)
        flash(f'Assignment "{assignment["title"]}" deleted.', "info")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
