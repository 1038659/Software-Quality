import datetime
import hashlib
import sqlite3
import member
from member import Member
from logger import Logger
import os
import zipfile
from custom_input import input
from userTypes import User, Consultant, SystemAdmin, SuperAdmin

@staticmethod
def get_current_user():
    conn = sqlite3.connect('live_healthy.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM CurrentUser')
    user_data = cursor.fetchone()
    conn.close()
    
    if user_data:
        user_id, first_name, last_name, username, password, role, registration_date = user_data
        logger = Logger()  # Assuming you have a way to initialize the logger
        if role == 'Consultant':
            return Consultant(first_name, last_name, username, password, logger, role, registration_date)
        elif role == 'SystemAdmin':
            return SystemAdmin(first_name, last_name, username, password, logger, role, registration_date)
        elif role == 'SuperAdmin':
            return SuperAdmin(first_name, last_name, username, password, logger, role, registration_date)
        else:
            return User(first_name, last_name, username, password, logger, role, registration_date)
    return None


class UserMethods:
        

    @staticmethod
    def check_username(username, role):
        if role == 'SuperAdmin':
            return True
        if len(username) > 10:
            print("Invalid username length. Username must be more than 10 characters.")
            return False
        if not username[0].isalpha() and username[0] != '_':
            print("Invalid username. Username must start with a letter or underscore (_).")
            return False
        allowed_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_'.")
        if not all(char in allowed_chars for char in username):
            print("Invalid username. Username can contain letters (a-z), numbers (0-9), underscores (_), apostrophes ('), and periods (.).")
            return False

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()
        cursor.execute('SELECT username FROM users WHERE username = ? OR username IN (SELECT username FROM members WHERE username = ?)', (username, username))
        result = cursor.fetchone()
        conn.close()

        if result:
            print("Username already exists! Please choose a different username.")
            return False

        return True


    @staticmethod
    def update_member_firstname(currentUser = get_current_user()):
        member_id = input("Enter member's ID: ")
        new_first_name = input("Enter new first name: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id FROM members WHERE id = ?
        ''', (member_id,))
        result = cursor.fetchone()

        if result is None:
            print("Member not found!")
            conn.close()
            currentUser.logger.log_activity(currentUser.first_name, "Member first name update failed: Member not found", is_suspicious=True)
            return

        cursor.execute('''
            UPDATE members
            SET first_name = ?
            WHERE id = ?
        ''', (new_first_name, member_id))
        conn.commit()
        conn.close()
        print("First name updated successfully!")
        currentUser.logger.log_activity(currentUser.first_name, "Member first name updated successfully")


    @staticmethod
    def update_member_password(currentUser = get_current_user()):
        member_id = input("Enter member's ID: ")
        new_password = input("Enter new password: ")

        if not UserMethods.check_password(new_password, currentUser.role):
            print("Invalid password. Please try again.")
            return

        hashed_new_password = UserMethods.hash_password(new_password)

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id FROM members WHERE id = ?
        ''', (member_id,))
        result = cursor.fetchone()

        if result is None:
            print("Member not found!")
            conn.close()
            currentUser.logger.log_activity(currentUser.first_name, "Member password update failed: Member not found", is_suspicious=True)
            return

        cursor.execute('''
            UPDATE members
            SET password = ?
            WHERE id = ?
        ''', (hashed_new_password, member_id))
        conn.commit()
        conn.close()
        print("Password updated successfully!")
        currentUser.logger.log_activity(currentUser.first_name, "Member password updated successfully")


    @staticmethod
    def update_member_last_name(currentUser = get_current_user()):
        member_id = input("Enter member's ID: ")
        new_last_name = input("Enter new last name: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id FROM members WHERE id = ?
        ''', (member_id,))
        result = cursor.fetchone()

        if result is None:
            print("Member not found!")
            conn.close()
            currentUser.logger.log_activity(currentUser.first_name, "Member last name update failed: Member not found", is_suspicious=True)
            return

        cursor.execute('''
            UPDATE members
            SET last_name = ?
            WHERE id = ?
        ''', (new_last_name, member_id))
        conn.commit()
        conn.close()
        print("Last name updated successfully!")
        currentUser.logger.log_activity(currentUser.first_name, "Member last name updated successfully")

    @staticmethod
    def check_password(password, role):
        if role == 'SuperAdmin':
            return True
        if len(password) < 12 or len(password) > 30:
            print("Invalid password length. Password must be between 12 and 30 characters.")
            return False

        has_lower = any(char.islower() for char in password)
        has_upper = any(char.isupper() for char in password)
        has_digit = any(char.isdigit() for char in password)
        has_special = any(char in "~!@#$%&_-+=`|\\(){}[]:;'<>,.?/" for char in password)

        if not (has_lower and has_upper and has_digit and has_special):
            print("Invalid password. Password must contain at least one lowercase letter, one uppercase letter, one digit, and one special character.")
            return False
        return True

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def save_to_db(user):
        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT,
                last_name TEXT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT,
                registration_date TEXT
            )
        ''')
        try:
            cursor.execute('''
                INSERT INTO users (first_name, last_name, username, password, role, registration_date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user.first_name, user.last_name, user.username, user.password, user.role, user.registration_date))
            conn.commit()
            user.logger.log_activity(user.first_name, "User saved to database")
        except sqlite3.IntegrityError:
            print("Username already exists! Please choose a different username.")
            user.logger.log_activity(user.first_name, "Failed to save user: Username already exists", is_suspicious=True)
            return False
        finally:
            conn.close()
        return True




    @staticmethod
    def create_new_member():
        return member.Member.create_member()




    @staticmethod
    def update_own_password(currentUser = get_current_user()):
        username = input("Enter your username: ")
        current_password = input("Enter your current password: ")
        new_password = UserMethods.check_password(input("Enter your new password: "))

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT password FROM users WHERE username = ?
        ''', (username,))
        result = cursor.fetchone()

        if result is None:
            print("User not found!")
            conn.close()
            currentUser.logger.log_activity(currentUser.first_name, "Password update user failed: User not found", is_suspicious=True)
            return

        stored_password = result[0]
        if stored_password != hashlib.sha256(current_password.encode()).hexdigest():
            print("Current password is incorrect!")
            conn.close()
            currentUser.logger.log_activity(currentUser.first_name, "Password update failed: Incorrect current password", is_suspicious=True)
            return

        hashed_new_password = hashlib.sha256(new_password.encode()).hexdigest()
        cursor.execute('''
            UPDATE users
            SET password = ?
            WHERE username = ?
        ''', (hashed_new_password, username))
        conn.commit()
        conn.close()
        print("Password updated successfully!")
        currentUser.logger.log_activity(currentUser.first_name, "Password updated successfully")


    @staticmethod 
    def update_member_firstname(currentUser = get_current_user()):
        id = input("Enter member's ID: ")
        firstname = input("Enter new first name: ")
        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE members
            SET first_name = ?
            WHERE id = ?
        ''', (firstname, id))
        conn.commit()
        conn.close()
        currentUser.logger.log_activity(currentUser.firs_name, "updated First name of user {id} successfully")

    @staticmethod
    def create_consultant():
        first_name = input("Enter first name: ")
        last_name = input("Enter last name: ")
        username = input("Enter username: ")
        password = input("Enter password: ")

        consultant = Consultant(first_name, last_name, username, password, get_current_user().logger)
        if UserMethods.save_to_db(consultant):
            print("Consultant created successfully!")
        else:
            print("Failed to create consultant.")

    @staticmethod
    def show_logs(logger = get_current_user().logger):
        logs = logger.read_logs()
        for log in logs:
            print(log)

    @staticmethod
    def get_unread_suspicious_activities():
        logger = get_current_user().logger
        suspicious_activities = logger.get_unread_suspicious_activities()
        for activity in suspicious_activities:
            print(activity)

    @staticmethod
    def list_users():
        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()
        cursor.execute('SELECT first_name, last_name, username, role FROM users')
        users = cursor.fetchall()
        conn.close()
        for user in users:
            print(f"Name: {user[0]} {user[1]}, Username: {user[2]}, Role: {user[3]}")

    @staticmethod
    def update_consultant_password():
        logger = get_current_user().logger
        consultant_id = input("Enter consultant's ID: ")
        new_password = input("Enter new password: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT password FROM users WHERE id = ?
        ''', (consultant_id,))
        result = cursor.fetchone()

        if result is None:
            print("User not found!")
            logger.log_activity(get_current_user().first_name, "Password update user failed: User not found", is_suspicious=True)
            conn.close()
            return

        hashed_new_password = hashlib.sha256(new_password.encode()).hexdigest()
        cursor.execute('''
            UPDATE users
            SET password = ?
            WHERE id = ?
        ''', (hashed_new_password, consultant_id))
        conn.commit()
        conn.close()
        print("Password updated successfully!")
        logger.log_activity(get_current_user().first_name, "Password updated successfully")

    @staticmethod
    def update_consultant_first_name():
        consultant_id = input("Enter consultant's ID: ")
        new_first_name = input("Enter new first name: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE users
            SET first_name = ?
            WHERE id = ?
        ''', (new_first_name, consultant_id))
        conn.commit()
        conn.close()
        print("First name updated successfully!")

    @staticmethod
    def update_consultant_last_name():
        consultant_id = input("Enter consultant's ID: ")
        new_last_name = input("Enter new last name: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE users
            SET last_name = ?
            WHERE id = ?
        ''', (new_last_name, consultant_id))
        conn.commit()
        conn.close()
        print("Last name updated successfully!")

    @staticmethod
    def delete_consultant():
        consultant_id = input("Enter consultant's ID: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            DELETE FROM users
            WHERE id = ?
        ''', (consultant_id,))
        conn.commit()
        conn.close()
        print("Consultant deleted successfully!")

    @staticmethod
    def create_backup():
        currentUser = get_current_user()
        logger = currentUser.logger
        backup_name = f'backup_{datetime.datetime.now().strftime("%Y%m%d%H%M%S")}.zip'
        with zipfile.ZipFile(backup_name, 'w') as backup_zip:
            # Add database file to the zip
            backup_zip.write('live_healthy.db')
            # Add activity log file to the zip
            backup_zip.write('activity.log')
        print(f"Backup {backup_name} created successfully!")
        logger.log_activity(currentUser.first_name, f"Backup {backup_name} created successfully")

    @staticmethod
    def restore_backup(logger, first_name, backup_name):
        with zipfile.ZipFile(backup_name, 'r') as backup_zip:
            backup_zip.extract('live_healthy.db')
            backup_zip.extract('activity.log')
        print(f"Backup {backup_name} restored successfully!")
        logger.log_activity(first_name, f"Backup {backup_name} restored successfully")

    @staticmethod
    def list_all_members():
        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM members')
        members = cursor.fetchall()
        conn.close()
        for member in members:
            print(f"ID: {member[0]}, Name: {member[1]} {member[2]}, Age: {member[3]}")

    @staticmethod
    def delete_member():
        currentuser = get_current_user()
        member_id = input("Enter member's ID: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id FROM members WHERE id = ?
        ''', (member_id,))
        result = cursor.fetchone()

        if result is None:
            print("Member not found!")
            conn.close()
            currentuser.logger.log_activity(currentuser.first_name, "Member deletion failed: Member not found", is_suspicious=True)
            return

        cursor.execute('''
            DELETE FROM members
            WHERE id = ?
        ''', (member_id,))
        conn.commit()
        conn.close()
        print("Member deleted successfully!")

    @staticmethod
    def create_system_admin(first_name, last_name, username, password):
        logger = get_current_user().logger
        while True:
            system_admin = SystemAdmin(first_name, last_name, username, password, logger)
            if system_admin.username:
                if UserMethods.save_to_db(system_admin):
                    print(f"System Admin {first_name} {last_name} created successfully!")
                    logger.log_activity(first_name, f"System Admin {first_name} {last_name} created successfully")
                    break
                else:
                    break
            else:
                print("Username must be unique and have a length of at least 8 characters and no longer than 10 characters.")
                print("Username must start with a letter or underscore (_).")
                print("Username can contain letters (a-z), numbers (0-9), underscores (_), apostrophes ('), and periods (.).")
                username = input("Please enter a valid username: ")

    @staticmethod
    def update_system_admin_password():
        current_user = get_current_user()
        system_admin_id = input("Enter system admin's ID: ")
        new_password = input("Enter new password: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT password FROM users WHERE id = ?
        ''', (system_admin_id,))
        result = cursor.fetchone()

        if result is None:
            print("User not found!")
            current_user.logger.log_activity(current_user.first_name, "Password update user failed: User not found", is_suspicious=True)
            conn.close()
            return

        hashed_new_password = hashlib.sha256(new_password.encode()).hexdigest()
        cursor.execute('''
            UPDATE users
            SET password = ?
            WHERE id = ?
        ''', (hashed_new_password, system_admin_id))
        conn.commit()
        conn.close()
        print("Password updated successfully!")
        current_user.logger.log_activity(current_user.first_name, "Password updated successfully")

    @staticmethod
    def update_system_admin_first_name():
        currentuser = get_current_user()
        logger = currentuser.logger
        first_name = currentuser.first_name
        system_admin_id = input("Enter system admin's ID: ")
        new_first_name = input("Enter new first name: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id FROM users WHERE id = ?
        ''', (system_admin_id,))
        result = cursor.fetchone()

        if result is None:
            print("System Admin not found!")
            conn.close()
            logger.log_activity(first_name, "System Admin first name update failed: System Admin not found", is_suspicious=True)
            return

        cursor.execute('''
            UPDATE users
            SET first_name = ?
            WHERE id = ?
        ''', (new_first_name, system_admin_id))
        conn.commit()
        conn.close()
        print("First name updated successfully!")
        logger.log_activity(first_name, "System Admin first name updated successfully")

    @staticmethod
    def update_system_admin_last_name():
        currentuser = get_current_user()
        logger = currentuser.logger
        first_name = currentuser.first_name
        system_admin_id = input("Enter system admin's ID: ")
        new_last_name = input("Enter new last name: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id FROM users WHERE id = ?
        ''', (system_admin_id,))
        result = cursor.fetchone()

        if result is None:
            print("System Admin not found!")
            conn.close()
            logger.log_activity(first_name, "System Admin last name update failed: System Admin not found", is_suspicious=True)
            return

        cursor.execute('''
            UPDATE users
            SET last_name = ?
            WHERE id = ?
        ''', (new_last_name, system_admin_id))
        conn.commit()
        conn.close()
        print("Last name updated successfully!")
        logger.log_activity(first_name, "System Admin last name updated successfully")

    @staticmethod
    def delete_system_admin():
        currentuser = get_current_user()
        logger = currentuser.logger
        first_name = currentuser.first_name
        system_admin_id = input("Enter system admin's ID: ")

        conn = sqlite3.connect('live_healthy.db')
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id FROM users WHERE id = ?
        ''', (system_admin_id,))
        result = cursor.fetchone()

        if result is None:
            print("System Admin not found!")
            conn.close()
            logger.log_activity(first_name, "System Admin deletion failed: System Admin not found", is_suspicious=True)
            return

        cursor.execute('''
            DELETE FROM users
            WHERE id = ?
        ''', (system_admin_id,))
        conn.commit()
        conn.close()
        print("System Admin deleted successfully!")
        logger.log_activity(first_name, "System Admin deleted successfully")



