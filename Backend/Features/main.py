from permissions import view_account, admin_check, loggindIn
from accounts import users, user_register
from auth import user_login, user_logout
def main():
    user_current = None
    while True:
        print("Gaming Database")
        print("1. Register")
        print("2. Login")
        print("3. View Account")
        print("4. Logout")
        print("5. Exit")

        choice = input("Please can you select an option: ")

        if choice == "1":
            user_register()
        
        elif choice == "2":
            if user_current is None:
                user_current = user_login(users)
        
        elif choice == "3":
            view_account(user_current,users, user_current)
        elif choice == "4":
            if loggindIn(user_current, users):
                user_current = user_logout()
            else:
                print("You are not logged in.")
        elif choice == "5":
            print("See you later! ")
            break
        else:
            print("Wrong option, please try again.")

if __name__ == "__main__":
    main()