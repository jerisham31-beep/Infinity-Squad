"""Route decorators."""
from functools import wraps
from flask import redirect, url_for, session, flash


def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login_page"))
        return view_func(*args, **kwargs)
    return wrapper


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if "username" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login_page"))
        if session.get("role") != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("home"))
        return view_func(*args, **kwargs)
    return wrapper
