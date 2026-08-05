# routes/pages_routes.py
# These routes serve the actual HTML pages (as opposed to the JSON /api/... routes).
# We keep them separate from the API routes/blueprints for clarity.
#
# Note: these routes don't check login on the server side. Instead, each
# protected page includes auth-guard.js, which checks for a saved token in
# the browser and redirects to /login if it's missing. This keeps the
# backend simple - the pages themselves are just static shells that fetch
# their real data from the API after loading.

from flask import Blueprint, render_template, redirect

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def home():
    """Root URL just sends people to the login page."""
    return redirect("/login")


@pages_bp.route("/login")
def login_page():
    return render_template("login.html")


@pages_bp.route("/register")
def register_page():
    return render_template("register.html")


@pages_bp.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")


@pages_bp.route("/lesson/<int:lesson_id>")
def lesson_page(lesson_id):
    # lesson_id gets passed into the template, which injects it into a
    # JavaScript variable so lesson.js knows which lesson to fetch.
    return render_template("lesson.html", lesson_id=lesson_id)


@pages_bp.route("/video/<int:lesson_id>")
def video_page(lesson_id):
    return render_template("video.html", lesson_id=lesson_id)


@pages_bp.route("/quiz/<int:content_id>")
def quiz_page(content_id):
    return render_template("quiz.html", content_id=content_id)
