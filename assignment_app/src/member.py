# import random
# import re
# import datetime
# import hashlib
# import sqlite3
import os
# from cryptography.hazmat.primitives.asymmetric import padding
# from cryptography.hazmat.primitives import hashes
# from custom_input import input
# from key_manager import private_key, public_key

# class Member:
#     cities = ["Amsterdam", "Rotterdam", "The Hague", "Utrecht", "Eindhoven", "Tilburg", "Groningen", "Almere", "Breda", "Nijmegen",""]

#     def __init__(self, first_name, last_name, age, gender, weight, street_name, house_number, zip_code, city, email, mobile_phone):
#         self.id = self.encrypt_input(self.generate_id())
#         self.first_name = self.encrypt_input(first_name)
#         self.last_name = self.encrypt_input(last_name)
#         self.age = self.encrypt_input(age)
#         self.gender = self.encrypt_input(gender)
#         self.weight = self.encrypt_input(weight)
#         self.street_name = self.encrypt_input(street_name)
#         self.house_number = self.encrypt_input(house_number)
#         self.zip_code = self.encrypt_input(self.validate_zip_code(zip_code))
#         self.city = self.encrypt_input(self.validate_city(city))
#         self.email = self.encrypt_input(self.validate_email(email))
#         self.mobile_phone = self.encrypt_input(self.validate_mobile_phone(mobile_phone))

#     def generate_id(self): 
#         year = datetime.datetime.now().year % 100
#         randomGenerate = random.randint(1000000, 9999999)
#         combined_number_str = str(year) + str(randomGenerate)
#         combined_number = int(combined_number_str)

#         digit_sum = sum(int(digit) for digit in combined_number_str)

#         remainder = digit_sum % 10

#         return f"{combined_number}{remainder}"

#     def validate_zip_code(self, zip_code):
#         while not re.match(r'^\d{4}[A-Z]{2}$', zip_code):
#             print("Invalid Zip Code format. Expected format: DDDDXX")
#             zip_code = input("Please enter a valid zip code: ")
#         return zip_code

#     def validate_city(self, city):
#         while city not in self.cities:
#             print(f"Invalid city. Choose from: {', '.join(self.cities)}")
#             city = input("Please enter a valid city: ")
#         return city

#     def validate_email(self, email):
#         while not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
#             print("Invalid email address format")
#             email = input("Please enter a valid email: ")
#         return email

#     def validate_mobile_phone(self, mobile_phone):
#         while not re.match(r'^\d{8}$', mobile_phone):
#             print("Invalid mobile phone format. Expected format: DDDDDDDD")
#             mobile_phone = input("Please enter a valid mobile phone: ")
#         return f"+31-6-{mobile_phone}"

#     def encrypt_input(self, data):
#         encrypted_data = public_key.encrypt(
#             data.encode(),
#             padding.OAEP(
#                 mgf=padding.MGF1(algorithm=hashes.SHA256()),
#                 algorithm=hashes.SHA256(),
#                 label=None
#             )
#         )
#         return encrypted_data.hex()

#     @staticmethod
#     def decrypt_input(encrypted_data):
#         try:
#             decrypted_data = private_key.decrypt(
#                 bytes.fromhex(encrypted_data),
#                 padding.OAEP(
#                     mgf=padding.MGF1(algorithm=hashes.SHA256()),
#                     algorithm=hashes.SHA256(),
#                     label=None
#                 )
#             )
#             return decrypted_data.decode()
#         except ValueError as e:
#             print(f"Decryption failed: {e}")
#             return None

#     @staticmethod
#     def create_member():
#         first_name = input("Enter first name: ")
#         last_name = input("Enter last name: ")
#         age = input("Enter age: ")
#         gender = input("Enter gender: ")
#         weight = input("Enter weight: ")
#         street_name = input("Enter street name: ")
#         house_number = input("Enter house number: ")
#         zip_code = input("Enter zip code: ")
#         city = input("Enter city: ")
#         email = input("Enter email: ")
#         mobile_phone = input("Enter mobile phone: ")
#         password = Member.hash_password(input("Enter password: "))
#         username = input("Enter username: ")

#         member = Member(
#             first_name, last_name, age, gender, weight, street_name, house_number, 
#             zip_code, city, email, mobile_phone
#         )
#         member.password = password  # Add password to member object
#         member.username = username  # Add username to member object

#         member.save_to_db()

#         print(f"Member {first_name} {last_name} registered successfully!")
    
#     @staticmethod
#     def hash_password(password):
#         return hashlib.sha256(password.encode()).hexdigest()

#     @staticmethod
#     def update_member_password():
#         member_id = input("Enter member ID: ")
#         current_password = Member.hash_password(input("Enter current password: "))
#         new_password = Member.hash_password(input("Enter new password: "))

#         conn = sqlite3.connect('DB_PATH')
#         cursor = conn.cursor()

#         cursor.execute('''
#             SELECT password FROM members WHERE id = ?
#         ''', (member_id,))
#         result = cursor.fetchone()

#         if result is None:
#             print("Member not found!")
#             return

#         stored_password_hash = result[0]

#         if stored_password_hash == current_password:
#             cursor.execute('''
#                 UPDATE members
#                 SET password = ?
#                 WHERE id = ?
#             ''', (new_password, member_id))
#             conn.commit()
#             print("Password updated successfully!")
#         else:
#             print("Incorrect password. Please try again.")

#         conn.close()

#     @staticmethod
#     def search_member():
#         search_key = input("Enter search key: ")

#         conn = sqlite3.connect('DB_PATH')
#         cursor = conn.cursor()

#         cursor.execute('''
#             SELECT id, first_name, last_name, age, gender, weight, street_name, house_number, zip_code, city, email, mobile_phone
#             FROM members
#         ''')

#         members = cursor.fetchall()

#         matching_members = []
#         for member in members:
#             decrypted_member = [member[0]] + [Member.decrypt_input(field) for field in member[1:]]
#             if any(search_key.lower() in field.lower() for field in decrypted_member):
#                 matching_members.append(decrypted_member)

#         if matching_members:
#             for member in matching_members:
#                 print(f"ID: {member[0]}, First Name: {member[1]}, Last Name: {member[2]}, Age: {member[3]}, Gender: {member[4]}, Weight: {member[5]}, Street Name: {member[6]}, House Number: {member[7]}, Zip Code: {member[8]}, City: {member[9]}, Email: {member[10]}, Mobile Phone: {member[11]}")
#         else:
#             print("No matching members found.")

#         conn.close()

#     def save_to_db(self):
#         conn = sqlite3.connect('DB_PATH')
#         cursor = conn.cursor()

#         cursor.execute('''
#             CREATE TABLE IF NOT EXISTS members (
#                 id TEXT PRIMARY KEY,
#                 first_name TEXT,
#                 last_name TEXT,
#                 age TEXT,
#                 gender TEXT,
#                 weight TEXT,
#                 street_name TEXT,
#                 house_number TEXT,
#                 zip_code TEXT,
#                 city TEXT,
#                 email TEXT,
#                 mobile_phone TEXT,
#                 password TEXT
#             )
#         ''')

#         cursor.execute('''
#             INSERT INTO members (id, first_name, last_name, age, gender, weight, street_name, house_number, zip_code, city, email, mobile_phone, password)
#             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         ''', (self.id, self.first_name, self.last_name, self.age, self.gender, self.weight, self.street_name, self.house_number, self.zip_code, self.city, self.email, self.mobile_phone, self.password))

#         conn.commit()
#         conn.close()





import random
import re
import datetime
import hashlib
import sqlite3
from custom_input import input

# relative DB path
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'live_healthy.db'))


class Member:
    cities = ["Amsterdam", "Rotterdam", "The Hague", "Utrecht", "Eindhoven", "Tilburg", "Groningen", "Almere", "Breda", "Nijmegen",""]

    def __init__(self, first_name, last_name, age, gender, weight, street_name, house_number, zip_code, city, email, mobile_phone):
        self.id = self.generate_id()
        self.first_name = first_name
        self.last_name = last_name
        self.age = age
        self.gender = gender
        self.weight = weight
        self.street_name = street_name
        self.house_number = house_number
        self.zip_code = self.validate_zip_code(zip_code)
        self.city = self.validate_city(city)
        self.email = self.validate_email(email)
        self.mobile_phone = self.validate_mobile_phone(mobile_phone)

    def generate_id(self): 
        year = datetime.datetime.now().year % 100
        randomGenerate = random.randint(1000000, 9999999)
        combined_number_str = str(year) + str(randomGenerate)
        combined_number = int(combined_number_str)

        digit_sum = sum(int(digit) for digit in combined_number_str)

        remainder = digit_sum % 10

        return f"{combined_number}{remainder}"

    def validate_zip_code(self, zip_code):
        while not re.match(r'^\d{4}[A-Z]{2}$', zip_code):
            print("Invalid Zip Code format. Expected format: DDDDXX")
            zip_code = input("Please enter a valid zip code: ")
        return zip_code

    def validate_city(self, city):
        while city not in self.cities:
            print(f"Invalid city. Choose from: {', '.join(self.cities)}")
            city = input("Please enter a valid city: ")
        return city

    def validate_email(self, email):
        while not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            print("Invalid email address format")
            email = input("Please enter a valid email: ")
        return email

    def validate_mobile_phone(self, mobile_phone):
        while not re.match(r'^\d{8}$', mobile_phone):
            print("Invalid mobile phone format. Expected format: DDDDDDDD")
            mobile_phone = input("Please enter a valid mobile phone: ")
        return f"+31-6-{mobile_phone}"

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def create_member():
        first_name = input("Enter first name: ")
        last_name = input("Enter last name: ")
        age = input("Enter age: ")
        gender = input("Enter gender: ")
        weight = input("Enter weight: ")
        street_name = input("Enter street name: ")
        house_number = input("Enter house number: ")
        zip_code = input("Enter zip code: ")
        city = input("Enter city: ")
        email = input("Enter email: ")
        mobile_phone = input("Enter mobile phone: ")
        password = Member.hash_password(input("Enter password: "))
        username = input("Enter username: ")

        member = Member(
            first_name, last_name, age, gender, weight, street_name, house_number, 
            zip_code, city, email, mobile_phone
        )
        member.password = password  # Add password to member object
        member.username = username  # Add username to member object

        member.save_to_db()

        print(f"Member {first_name} {last_name} registered successfully!")
    
    @staticmethod
    def update_member_password():
        member_id = input("Enter member ID: ")
        current_password = Member.hash_password(input("Enter current password: "))
        new_password = Member.hash_password(input("Enter new password: "))

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT password FROM members WHERE id = ?
        ''', (member_id,))
        result = cursor.fetchone()

        if result is None:
            print("Member not found!")
            return

        stored_password_hash = result[0]

        if stored_password_hash == current_password:
            cursor.execute('''
                UPDATE members
                SET password = ?
                WHERE id = ?
            ''', (new_password, member_id))
            conn.commit()
            print("Password updated successfully!")
        else:
            print("Incorrect password. Please try again.")

        conn.close()

    @staticmethod
    def search_member():
        search_key = input("Enter search key: ")

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, first_name, last_name, age, gender, weight, street_name, house_number, zip_code, city, email, mobile_phone
            FROM members
        ''')

        members = cursor.fetchall()

        matching_members = []
        for member in members:
            if any(search_key.lower() in str(field).lower() for field in member):
                matching_members.append(member)

        if matching_members:
            for member in matching_members:
                print(f"ID: {member[0]}, First Name: {member[1]}, Last Name: {member[2]}, Age: {member[3]}, Gender: {member[4]}, Weight: {member[5]}, Street Name: {member[6]}, House Number: {member[7]}, Zip Code: {member[8]}, City: {member[9]}, Email: {member[10]}, Mobile Phone: {member[11]}")
        else:
            print("No matching members found.")

        conn.close()

    def save_to_db(self):
        conn = sqlite3.connect('DB_PATH')
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS members (
                id TEXT PRIMARY KEY,
                first_name TEXT,
                last_name TEXT,
                age TEXT,
                gender TEXT,
                weight TEXT,
                street_name TEXT,
                house_number TEXT,
                zip_code TEXT,
                city TEXT,
                email TEXT,
                mobile_phone TEXT,
                password TEXT
            )
        ''')

        cursor.execute('''
            INSERT INTO members (id, first_name, last_name, age, gender, weight, street_name, house_number, zip_code, city, email, mobile_phone, password)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (self.id, self.first_name, self.last_name, self.age, self.gender, self.weight, self.street_name, self.house_number, self.zip_code, self.city, self.email, self.mobile_phone, self.password))

        conn.commit()
        conn.close()