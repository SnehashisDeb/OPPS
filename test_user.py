
from models.user_model import create_user, get_user_by_email, verify_password

name = "Test Student"
email = "test@example.com"
password = "student123"

result = create_user(name, email, password)

if result:
    print("User registered successfully!")
else:
    print("Registration failed. The email may already exist.")

user = get_user_by_email(email)

if user:
    print("User found:", user["name"])

    if verify_password(user["password_hash"], password):
        print("Password verification successful!")
    else:
        print("Password verification failed!")
