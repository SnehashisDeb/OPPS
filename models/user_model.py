
import sqlite3


from database import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


def create_user(name, email, password):
    connection = get_db_connection()

    try:
        password_hash = generate_password_hash(password)

        connection.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (name, email, password_hash, "student")
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_user_by_email(email):
    connection = get_db_connection()

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        return user

    finally:
        connection.close()


def verify_password(stored_hash, password):
    return check_password_hash(stored_hash, password)
