"""Input validation utilities."""
import re

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,20}$")


def validate_email(email):
    if not email or not EMAIL_RE.match(email.strip()):
        return "Please enter a valid email address."
    return None


def validate_username(username):
    if not username or not USERNAME_RE.match(username.strip()):
        return "Username must be 3-20 characters (letters, numbers, underscore only)."
    return None


def validate_password(password):
    errors = []
    if not password or len(password) < 8:
        errors.append("Password must be at least 8 characters.")
    if password and not re.search(r"[A-Z]", password):
        errors.append("Password must contain at least one uppercase letter.")
    if password and not re.search(r"[a-z]", password):
        errors.append("Password must contain at least one lowercase letter.")
    if password and not re.search(r"[0-9]", password):
        errors.append("Password must contain at least one number.")
    if password and not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        errors.append("Password must contain at least one special character.")
    return errors


def allowed_file(filename, allowed_extensions):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions
