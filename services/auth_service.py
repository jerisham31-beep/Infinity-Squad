"""Authentication service."""
from werkzeug.security import check_password_hash, generate_password_hash
from utils.db import execute_query
from utils.validators import validate_email, validate_password, validate_username


def hash_password(password):
    return generate_password_hash(password)


def verify_password(stored_password, provided_password):
    """Verify password; supports legacy plain-text passwords."""
    if stored_password.startswith("pbkdf2:") or stored_password.startswith("scrypt:"):
        return check_password_hash(stored_password, provided_password)
    return stored_password == provided_password


def upgrade_password_if_plain(username, stored_password, provided_password):
    if not (stored_password.startswith("pbkdf2:") or stored_password.startswith("scrypt:")):
        if stored_password == provided_password:
            execute_query(
                "UPDATE students SET password=%s WHERE username=%s",
                (hash_password(provided_password), username),
                commit=True,
            )
            return True
    return False


def register_user(fullname, email, username, password, confirm_password):
    errors = []
    email_err = validate_email(email)
    username_err = validate_username(username)
    if email_err:
        errors.append(email_err)
    if username_err:
        errors.append(username_err)
    pwd_errors = validate_password(password)
    errors.extend(pwd_errors)
    if password != confirm_password:
        errors.append("Passwords do not match.")
    if errors:
        return False, errors

    existing = execute_query(
        "SELECT id FROM students WHERE username=%s OR email=%s",
        (username.strip(), email.strip().lower()),
        fetch_one=True,
    )
    if existing:
        return False, ["Username or email already exists."]

    execute_query(
        """
        INSERT INTO students (fullname, email, username, password, role)
        VALUES (%s, %s, %s, %s, 'student')
        """,
        (fullname.strip(), email.strip().lower(), username.strip(), hash_password(password)),
        commit=True,
    )
    return True, []


def authenticate_user(username, email, password):
    user = execute_query(
        "SELECT * FROM students WHERE username=%s AND email=%s",
        (username.strip(), email.strip().lower()),
        fetch_one=True,
    )
    if not user:
        return None, "Invalid username, email, or password."

    stored = user.get("password", "")
    if verify_password(stored, password):
        upgrade_password_if_plain(username, stored, password)
        return user, None
    return None, "Invalid username, email, or password."
