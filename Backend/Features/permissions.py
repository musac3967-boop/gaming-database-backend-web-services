def loggindIn (usernameFirst, users
               ):
    if usernameFirst is None:
        return False
    elif usernameFirst not in users:
        return False
    return True

def owner_check(users, username_owner):
    if username_owner not in users:
        return False
    return True

def check_owner(usernameFirst, username_owner):
    if usernameFirst != username_owner:
        return False

    return True

def check_account_access(usernameFirst, users, username_owner):
    if not loggindIn(usernameFirst, users):
        return False

    elif not owner_check(users, username_owner):
        return False

    elif not check_owner(usernameFirst, username_owner):
        return False

    return True


def view_account(usernameFirst, users, current_user):
    if not check_account_access(current_user, users, usernameFirst):
        print("Access denied. Please log in.")
        return

    if usernameFirst not in users:
        print("Account not found.")
        return

    user_info = users[usernameFirst]
    print("Username:", usernameFirst)
    print("Email:",user_info.get("email", "Not set"))
    print("Role:", user_info.get("role", "Not set"))


def admin_check (usernameFirst, users):
    if not loggindIn(usernameFirst, users):
        return False
    
    if users[usernameFirst].get("role") == "Admin":
        return True

    return False