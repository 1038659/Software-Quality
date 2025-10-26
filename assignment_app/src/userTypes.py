import datetime
from member import Member
from logger import Logger

from custom_input import input
from userMethods import UserMethods



class User:
    def __init__(self, first_name, last_name, username, password, logger, role=None, registration_date=datetime.datetime.now()):
        self.first_name = first_name
        self.last_name = last_name
        self.username = UserMethods.check_username(username, role)
        if UserMethods.check_password(password, role):
            self.password = UserMethods.hash_password(password)

        self.logger = logger
        self.role = role
        self.registration_date = registration_date

class Consultant(User):
    role = 'Consultant'

    def __init__(self, first_name, last_name, username, password, logger, role='Consultant', registration_date=datetime.datetime.now()):
        super().__init__(first_name, last_name, username, password, logger, role, registration_date)

class SystemAdmin(Consultant):
    role = 'SystemAdmin'

    def __init__(self, first_name, last_name, username, password, logger, role='SystemAdmin', registration_date=datetime.datetime.now()):
        super().__init__(first_name, last_name, username, password, logger, role, registration_date)

class SuperAdmin(SystemAdmin):
    role = 'SuperAdmin'

    def __init__(self, first_name, last_name, username, password, logger, role='SuperAdmin', registration_date=datetime.datetime.now()):
        super().__init__(first_name, last_name, username, password, logger, role, registration_date)
