import hashlib
import secrets
import hmac
import time

failed_attempts = {}
locked_until = {}

MaxAttempts = 4
locked = 300


def hash_password(password):
    salt = secrets.token_hex(16)
    hashed_password = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()
    return salt + "$" + hashed_password

def hash_salt (password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()


def password_verified(password_stored, password_entered):
    salt, hash_stored = password_stored.split("$")
    hash_entered = hash_salt(password_entered, salt)
    return hmac.compare_digest(hash_stored, hash_entered)

def attempt(username):
    if username not in failed_attempts:
        failed_attempts[username] = 0

    failed_attempts[username] += 1

    if failed_attempts[username] >= MaxAttempts:
        locked_until[username] = time.monotonic() + locked
        print("Account locked for 5 minutes.")
    else:
        print("Incorrect username or password.")

def lockout_checked(username):
    if username in locked_until:
        if time.monotonic() < locked_until[username]:
            return True
        else:
            del locked_until[username]
            failed_attempts[username] = 0

    return False

def user_login(users):
    username = input("Please can you enter your username: ")
    password = input("Please can you enter your password: ")

    if username not in users:
        print("Your username or password is incorrect")
        return None

    elif lockout_checked(username):
        print("Your account will be temporarily locked.")
        return None

    elif not password_verified(users[username]["password"], password):
        attempt(username)
        return None

    else:
        failed_attempts[username] = 0
        print("Login successful!")
        return username

def user_logout():
    print("You have logged out.")
    return None