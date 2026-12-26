
from auth import hash_password

users = {}


def check_username(username):
    if username == "":
        print("Username cannot be empty.")
        return False
    elif username in users:
        print("That username is already taken.")
        return False
    elif len(username) > 40:
        print("Username too long.")
        return False

    return True


def check_email(email):
    if email == "":
        print("Email cannot be empty.")
        return False
    elif len(email) > 100:
        print("Email too long.")
        return False
    elif "@" not in email or "." not in email:
        print("Invalid email address.")
        return False

    email_exists = False

    for user in users.values():
        if user["email"] == email:
            email_exists = True
            break

    if email_exists:
        print("Email already exists.")
        return False

    return True


def check_password(password, password_Confirmed):
    if password != password_Confirmed:
        print("Passwords do not match.")
        return False
    elif len(password) < 8:
        print("Password too short.")
        return False

    return True


def user_register():
    username = input("Please enter your username: ").strip()
    email = input("Please enter your email: ").strip().lower()
    password = input("Please enter your password: ")
    password_Confirmed = input("Please can you confirm your password: ")

    if not check_username(username):
        return

    elif not check_email(email):
        return

    elif not check_password(password, password_Confirmed):
        return

    else:
        users[username] = {
            "email": email,
            "password": hash_password(password),
            "role": "User"
        }

        print("Registration successful!")
