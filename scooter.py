from datetime import datetime
from typing import Optional, Tuple

class UserRole:
    SUPER_ADMIN = "SuperAdministrator"
    SYSTEM_ADMIN = "SystemAdministrator"
    SERVICE_ENGINEER = "ServiceEngineer"

class Scooter:
    def __init__(
        self,
        brand: str,
        model: str,
        serial_number: str,
        top_speed: float,
        battery_capacity: float,
        soc: float,
        target_range_soc: Tuple[float, float],
        location: Tuple[float, float],
        out_of_service: bool,
        mileage: float,
        last_maintenance_date: Optional[str] = None
    ):
        self.brand = brand
        self.model = model
        self.serial_number = serial_number
        self.top_speed = top_speed
        self.battery_capacity = battery_capacity
        self.soc = soc
        self.target_range_soc = target_range_soc
        self.location = location
        self.out_of_service = out_of_service
        self.mileage = mileage
        self.last_maintenance_date = last_maintenance_date
        self.in_service_date = datetime.now().isoformat(timespec='seconds')

    def edit_attribute(self, role: str, attr: str, value):
        editable_by_admin = {
            "brand", "model", "serial_number", "top_speed", "battery_capacity",
            "soc", "target_range_soc", "location", "out_of_service", "mileage", "last_maintenance_date"
        }
        editable_by_engineer = {
            "top_speed", "battery_capacity", "soc", "target_range_soc", "location",
            "out_of_service", "mileage", "last_maintenance_date"
        }
        if role in [UserRole.SUPER_ADMIN, UserRole.SYSTEM_ADMIN]:
            if attr in editable_by_admin:
                setattr(self, attr, value)
            else:
                raise PermissionError(f"{role} cannot edit attribute '{attr}'")
        elif role == UserRole.SERVICE_ENGINEER:
            if attr in editable_by_engineer:
                setattr(self, attr, value)
            else:
                raise PermissionError(f"{role} cannot edit attribute '{attr}'")
        else:
            raise PermissionError(f"Unknown role: {role}")

    @staticmethod
    def validate_serial_number(sn: str) -> bool:
        return sn.isalnum() and 10 <= len(sn) <= 17

    @staticmethod
    def validate_location(lat: float, lon: float) -> bool:
        return (
            51.85 <= lat <= 51.99 and
            4.40 <= lon <= 4.60 and
            round(lat, 5) == lat and
            round(lon, 5) == lon
        )

    @staticmethod
    def validate_maintenance_date(date_str: str) -> bool:
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    