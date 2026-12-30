
import sqlite3
import hashlib
import secrets
import hmac
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = (
    PROJECT_ROOT / "operator_app" / "database" / "security_system.db"
)

ITERATIONS = 600_000


def hash_password(password):
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return f"{salt.hex()}:{password_hash.hex()}"


def verify_password(password, stored_hash):
    try:
        salt_hex, original_hash = stored_hash.split(":")
        salt = bytes.fromhex(salt_hex)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            ITERATIONS
        )

        return hmac.compare_digest(
            new_hash.hex(),
            original_hash
        )

    except (ValueError, TypeError):
        return False


def register_user(full_name, email, user_id, password):
    full_name = full_name.strip()
    email = email.strip().lower()
    user_id = user_id.strip().lower()

    if not all([full_name, email, user_id, password]):
        return {
            "success": False,
            "message": "All fields are required."
        }

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return {
            "success": False,
            "message": "Enter a valid email address."
        }

    password_hash = hash_password(password)

    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT user_id FROM users
                WHERE lower(user_id) = ? OR lower(email) = ?
                """,
                (user_id, email)
            )

            if cursor.fetchone():
                return {
                    "success": False,
                    "message": "User ID or Email already exists."
                }

            cursor.execute(
                """
                INSERT INTO users
                (user_id, full_name, email, password_hash)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, full_name, email, password_hash)
            )

        return {
            "success": True,
            "message": "Registration successful."
        }

    except sqlite3.Error:
        return {
            "success": False,
            "message": "Unable to register. Please try again."
        }


def login_user(user_id, password):
    user_id = user_id.strip().lower()

    if not user_id or not password:
        return {
            "success": False,
            "message": "Enter your User ID and password."
        }

    try:
        with sqlite3.connect(DATABASE_PATH) as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT full_name, password_hash
                FROM users
                WHERE lower(user_id) = ?
                """,
                (user_id,)
            )

            user = cursor.fetchone()

        if user and verify_password(password, user[1]):
            return {
                "success": True,
                "message": "Login successful.",
                "user_id": user_id,
                "full_name": user[0]
            }

        return {
            "success": False,
            "message": "Invalid User ID or password."
        }

    except sqlite3.Error:
        return {
            "success": False,
            "message": "Unable to log in. Please try again."
        }
