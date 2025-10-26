from userMethods import Consultant, SystemAdmin, SuperAdmin
from custom_input import input
from userMethods import UserMethods

class Menu:
    def __init__(self, user):
        self.user = user

    def display_menu(self):
        raise NotImplementedError("Subclasses should implement this method")

    def handle_choice(self, choice):
        raise NotImplementedError("Subclasses should implement this method")

    def run(self):
        while True:
            self.display_menu()
            choice = input("Enter your choice: ")
            if not self.handle_choice(choice):
                break

class ConsultantMenu(Menu):
    def __init__(self, user):
        super().__init__(user)

    def display_menu(self):
        print("\nConsultant Menu")
        print("1. Create New Member")
        print("2. Update own Password")
        print("3. Update member first name")
        print("4. Update member last name")
        print("5. Update member password")

    def handle_choice(self, choice):
        if choice == '1':
            UserMethods.create_new_member()
        elif choice == '2':
            UserMethods.update_own_password()
        elif choice == '3':
            UserMethods.update_member_firstname()
        elif choice == '4':
            UserMethods.update_member_last_name()
        elif choice == '5':
            UserMethods.update_member_password()
        else:
            print("Invalid choice. Please try again.")
        return True

class SystemAdminMenu(ConsultantMenu):
    def __init__(self, user):
        super().__init__(user)

    def display_menu(self):
        super().display_menu()
        print("4. Create Consultant")
        print("5. List Users")
        print("6. Update Consultant Password")
        print("7. Update Consultant First Name")
        print("8. Update Consultant Last Name")
        print("9. Delete Consultant")
        print("10. Make Backup")
        print("11. Restore Backup")
        print("12. Show Logs")
        print("13. Delete Member")
        print("14. Read Logs")
        print("15. Get Unread Suspicious Activities")
        print("16. Exit")

    def handle_choice(self, choice):
        if choice in ['1', '2', '3']:
            return super().handle_choice(choice)
        elif choice == '4':
            first_name = input("Enter first name: ")
            last_name = input("Enter last name: ")
            username = input("Enter username: ")
            password = input("Enter password: ")
            UserMethods.create_consultant(first_name, last_name, username, password)
        elif choice == '5':
            UserMethods.list_users()
        elif choice == '6':
            UserMethods.update_consultant_password()
        elif choice == '7':
            UserMethods.update_consultant_first_name()
        elif choice == '8':
            UserMethods.update_consultant_last_name()
        elif choice == '9':
            UserMethods.delete_consultant()
        elif choice == '10':
            UserMethods.create_backup()
        elif choice == '11':
            UserMethods.restore_backup(input("Enter backup file name: "))
        elif choice == '12':
            UserMethods.show_logs()
        elif choice == '13':
            UserMethods.delete_member()
        elif choice == '14':
            UserMethods.read_logs()
        elif choice == '15':
            UserMethods.get_unread_suspicious_activities()
        elif choice == '16':
            return False
        else:
            print("Invalid choice. Please try again.")
        return True

class SuperAdminMenu(SystemAdminMenu):
    def __init__(self, user):
        super().__init__(user)

    def display_menu(self):
        super().display_menu()
        print("17. Create System Admin")
        print("18. List All Members")
        print("19. Exit")

    def handle_choice(self, choice):
        if choice in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16']:
            return super().handle_choice(choice)
        elif choice == '17':
            first_name = input("Enter first name: ")
            last_name = input("Enter last name: ")
            username = input("Enter username: ")
            password = input("Enter password: ")
            UserMethods.create_system_admin(first_name, last_name, username, password,  UserMethods.logger)
        elif choice == '18':
            UserMethods.list_all_members()
        elif choice == '19':
            return False
        else:
            print("Invalid choice. Please try again.")
        return True
