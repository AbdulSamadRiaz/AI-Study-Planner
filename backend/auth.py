import hashlib
import json
from pathlib import Path

USERS_FILE = Path(__file__).resolve().parent.parent / "quizzes and vview queue" / "users.json"


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def load_users() -> dict:
    if not USERS_FILE.exists():
        return {}
    try:
        return json.loads(USERS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_users(users: dict) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")


def register_user(name: str, email: str, password: str) -> tuple[bool, str]:
    clean_name = name.strip()
    clean_email = email.strip().lower()

    if not clean_name or not clean_email or not password:
        return False, "Please fill in Name, Email, and Password."
    if "@" not in clean_email or "." not in clean_email:
        return False, "Please enter a valid email address."
    if len(password) < 4:
        return False, "Password must be at least 4 characters long."

    users = load_users()
    if clean_email in users:
        return False, "This email is already registered. Please log in."

    users[clean_email] = {
        "name": clean_name,
        "email": clean_email,
        "password_hash": _hash_password(password),
    }
    save_users(users)
    return True, "Registration successful! Please log in."


def authenticate_user(email: str, password: str) -> tuple[bool, dict | str]:
    clean_email = email.strip().lower()
    users = load_users()
    user = users.get(clean_email)

    if not user or user["password_hash"] != _hash_password(password):
        return False, "Invalid email or password."

    return True, user