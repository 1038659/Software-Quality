import uuid
from datetime import datetime
import random
import string

PREDEFINED_CITIES = [
    "Rotterdam", "Amsterdam", "Utrecht", "Eindhoven", "Groningen",
    "Maastricht", "Leiden", "Delft", "Tilburg", "Arnhem"
]

def generate_zip_code():
    digits = ''.join(random.choices(string.digits, k=4))
    letters = ''.join(random.choices(string.ascii_uppercase, k=2))
    return f"{digits}{letters}"

def generate_driving_license():
    if random.choice([True, False]):
        prefix = ''.join(random.choices(string.ascii_uppercase, k=2))
        digits = ''.join(random.choices(string.digits, k=7))
        return f"{prefix}{digits}"
    else:
        prefix = random.choice(string.ascii_uppercase)
        digits = ''.join(random.choices(string.digits, k=7))
        return f"{prefix}{digits}"

def generate_customer_id():
    return str(uuid.uuid4())

class Traveller:
    def __init__(
        self, first_name, last_name, birthday, gender,
        street_name, house_number, zip_code, city,
        email, mobile_phone, driving_license_number,
        registered_by
    ):
        self.customer_id = generate_customer_id()
        self.registration_date = datetime.now().isoformat()
        self.first_name = first_name
        self.last_name = last_name
        self.birthday = birthday
        self.gender = gender
        self.street_name = street_name
        self.house_number = house_number
        self.zip_code = zip_code
        self.city = city
        self.email = email
        self.mobile_phone = mobile_phone
        self.driving_license_number = driving_license_number
        self.registered_by = registered_by  # 'SystemAdministrator' or 'SuperAdministrator'

    def to_dict(self):
        return self.__dict__

# Example usage:
def register_traveller(data, registered_by):
    # Validate city
    if data['city'] not in PREDEFINED_CITIES:
        raise ValueError("City must be one of the predefined cities.")
    # Validate zip code format
    if not (len(data['zip_code']) == 6 and
            data['zip_code'][:4].isdigit() and
            data['zip_code'][4:].isupper()):
        raise ValueError("Zip code must be in format DDDDXX.")
    # Validate mobile phone
    if not (len(data['mobile_phone']) == 8 and data['mobile_phone'].isdigit()):
        raise ValueError("Mobile phone must be 8 digits.")
    # Validate email
    from db import validate_email
    ok_email, why = validate_email(data.get('email', ''))
    if not ok_email:
        raise ValueError(f"Invalid email: {why}")
    # Validate driving license number
    dl = data['driving_license_number']
    if not (
        (len(dl) == 9 and dl[:2].isupper() and dl[2:].isdigit()) or
        (len(dl) == 8 and dl[0].isupper() and dl[1:].isdigit())
    ):
        raise ValueError("Driving license number must be XXDDDDDDD or XDDDDDDD.")
    traveller = Traveller(
        first_name=data['first_name'],
        last_name=data['last_name'],
        birthday=data['birthday'],
        gender=data['gender'],
        street_name=data['street_name'],
        house_number=data['house_number'],
        zip_code=data['zip_code'],
        city=data['city'],
        email=data['email'],
        mobile_phone=data['mobile_phone'],
        driving_license_number=data['driving_license_number'],
        registered_by=registered_by
    )
    return traveller

# Example:
if __name__ == "__main__":
    sample_data = {
        "first_name": "Jan",
        "last_name": "Jansen",
        "birthday": "1990-05-12",
        "gender": "male",
        "street_name": "Hoofdstraat",
        "house_number": "123",
        "zip_code": generate_zip_code(),
        "city": random.choice(PREDEFINED_CITIES),
        "email": "jan.jansen@example.com",
        "mobile_phone": "12345678",
        "driving_license_number": generate_driving_license()
    }
    traveller = register_traveller(sample_data, "System Administrator")
    print(traveller.to_dict())