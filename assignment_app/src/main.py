import sqlite3
import os
from logger import Logger
from member import Member
from userTypes import Consultant, SystemAdmin, SuperAdmin
import menus

# Use a relative path to the bundled database so renaming the parent folder won't break the app
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'live_healthy.db'))

logger = Logger()
def login():
    username = input("Enter username: ")
    password = input("Enter password: ")



    if(username == "" and password == ""):
        print("Please enter a username and password")
        return True  
    
    import sqlite3
    import os
    from logger import Logger
    from member import Member
    from userTypes import Consultant, SystemAdmin, SuperAdmin
    import menus

    DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'live_healthy.db'))

    logger = Logger()

    def login():
        username = input("Enter username: ")
        password = input("Enter password: ")

        if (username == "" and password == ""):
            print("Please enter a username and password")
            return True

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM CurrentUser")
            cursor.execute("INSERT INTO CurrentUser VALUES (?, ?, ?, ?, ?, ?, ?)", user)
            print("Logged in successfully")
            print("Welcome, " + user[1], user[2])
            conn.commit()
            conn.close()
            return True
        else:
            print("Invalid username or password")
            return False


    def main():
        conn = sqlite3.connect(DB_PATH)
        global logger
        cursor = conn.cursor()
        conn.commit()
        while not login():
            pass
        cursor.execute("SELECT * FROM CurrentUser")
        current_user_data = cursor.fetchone()

        if current_user_data[5] == "SuperAdmin":
            current_user = SuperAdmin(current_user_data[1], current_user_data[2], current_user_data[3], current_user_data[4], logger, current_user_data[5], current_user_data[6])
            super_admin_menu = menus.SuperAdminMenu(current_user)
            while True:
                super_admin_menu.display_menu()
                choice = input("Enter your choice: ")
                if not super_admin_menu.handle_choice(choice):
                    break
        elif current_user_data[5] == "SystemAdmin":
            current_user = SystemAdmin(current_user_data[1], current_user_data[2], current_user_data[3], current_user_data[4], logger, current_user_data[5], current_user_data[6])
            system_admin_menu = menus.SystemAdminMenu(current_user)
            while True:
                system_admin_menu.display_menu()
                choice = input("Enter your choice: ")
                if not system_admin_menu.handle_choice(choice):
                    break
        elif current_user_data[5] == "Consultant":
            current_user = Consultant(current_user_data[1], current_user_data[2], current_user_data[3], current_user_data[4], logger, current_user_data[5], current_user_data[6])
            consultant_menu = menus.ConsultantMenu(current_user)
            while True:
                consultant_menu.display_menu()
                choice = input("Enter your choice: ")
                if not consultant_menu.handle_choice(choice):
                    break


    if __name__ == "__main__":
        main()