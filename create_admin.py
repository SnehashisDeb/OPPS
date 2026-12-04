
from database import get_db_connection
from werkzeug.security import generate_password_hash
from getpass import getpass


def create_admin():
    print("=== OPPS Admin Account Setup ===")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()
    password = getpass("Enter admin password (minimum 8 characters): ")
    confirm_password = getpass("Confirm admin password: ")

    if not name or not email or not password:
        print("All fields are required.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    connection = get_db_connection()

    try:
        existing_user = connection.execute(
            "SELECT user_id FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing_user:
            print("An account with this email already exists.")
            return

        password_hash = generate_password_hash(password)

        connection.execute(
            """
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
            """,
            (name, email, password_hash, "admin")
        )

        connection.commit()
        print("Admin account created successfully!")

    except Exception as error:
        print("Admin account creation failed:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    create_admin()
