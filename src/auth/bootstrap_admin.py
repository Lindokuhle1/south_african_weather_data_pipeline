
import getpass

from src.auth.repository import (
    create_user,
    get_user_by_email,
)
from src.auth.security import hash_password


def main():
    print("Initial Super Admin Setup")
    print("-------------------------")

    email = input("Admin email: ").strip().lower()

    if not email:
        print("Email is required.")
        return

    if get_user_by_email(email):
        print("An account with this email already exists.")
        return

    password = getpass.getpass("Admin password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if len(password.encode("utf-8")) > 72:
        print("Password cannot exceed 72 UTF-8 bytes.")
        return

    password_hash = hash_password(password)

    user = create_user(
        email=email,
        password_hash=password_hash,
        role="super_admin",
    )

    if user:
        print(f"Super admin created successfully: {email}")
    else:
        print("Unable to create super admin.")


if __name__ == "__main__":
    main()
