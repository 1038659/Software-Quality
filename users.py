class User:
    def __init__(self, username, role):
        self.username = username
        self.role = role

class SuperAdministrator(User):
    def __init__(self, username):
        super().__init__(username, "SuperAdministrator")
    
    def create_system_admin(self, username):
        return SystemAdministrator(username)
    
    def manage_system_admin(self, system_admin, action):
        # Placeholder for managing system admin accounts
        pass
import db
from typing import Optional, Dict, Any, List


class User:
    def __init__(self, username: str, role: str):
        self.username = username
        self.role = role


class SuperAdministrator(User):
    def __init__(self, username: str):
        super().__init__(username, "SuperAdministrator")

    def create_system_admin(self, username: str, password: Optional[str] = None) -> bool:
        """Create a SystemAdministrator user in the DB. Returns True on success."""
        try:
            return db.create_user(username, 'SystemAdministrator', password=password)
        except Exception:
            return False

    def manage_system_admin(self, target_username: str, action: str, **kwargs) -> Any:
        """Manage system admin accounts. Supported actions:
        - 'delete' : delete the user
        - 'set_password' : set password (pass password=...)
        - 'list' : return list of system admins
        """
        action = action.lower()
        if action == 'delete':
            return db.delete_user(target_username)
        if action == 'set_password':
            pw = kwargs.get('password')
            if not pw:
                raise ValueError('password is required for set_password')
            return db.set_user_password(target_username, pw)
        if action == 'list':
            users = db.list_users()
            return [u for u in users if u.get('role') == 'SystemAdministrator']
        raise ValueError(f'unsupported action: {action}')


class SystemAdministrator(User):
    def __init__(self, username: str):
        super().__init__(username, "SystemAdministrator")

    def create_traveler(self, trav: Dict[str, Any]) -> bool:
        """Create a traveller record. Expects a dict compatible with db.add_traveller."""
        return db.add_traveller(trav)

    def create_service_engineer(self, username: str, password: Optional[str] = None) -> bool:
        return db.create_user(username, 'ServiceEngineer', password=password)

    def add_scooter(self, scooter_info: Dict[str, Any]) -> bool:
        """Add a scooter. scooter_info must include 'serial_number' and 'soc' at minimum."""
        return db.add_scooter(scooter_info)

    def update_scooter(self, serial_number: str, updated_info: Dict[str, Any]) -> bool:
        """Update scooter fields identified by serial_number."""
        return db.update_scooter_fields(serial_number, updated_info)

    def delete_scooter(self, serial_number: str) -> bool:
        """Delete scooter by serial_number."""
        return db.delete_scooter(serial_number)


class ServiceEngineer(User):
    def __init__(self, username: str):
        super().__init__(username, "ServiceEngineer")

    def update_scooter_attributes(self, serial_number: str, attributes: Dict[str, Any]) -> bool:
        """Service engineers can update a subset of scooter attributes (e.g. soc, last_maintenance_date).
        This delegates to db.update_scooter_fields which validates allowed fields.
        """
        return db.update_scooter_fields(serial_number, attributes)


class Traveler(User):
    def __init__(self, username: str):
        super().__init__(username, "Traveler")
