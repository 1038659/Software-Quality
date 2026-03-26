from enum import Enum
from dataclasses import dataclass
from typing import Literal

class Permission(Enum):
    """Available permissions in the system"""
    CREATE_USER = "create_user"
    DELETE_USER = "delete_user"
    EDIT_USER = "edit_user"
    VIEW_REPORTS = "view_reports"
    MANAGE_ROLES = "manage_roles"
    SYSTEM_CONFIG = "system_config"
    VIEW_OWN_DATA = "view_own_data"
    EDIT_OWN_DATA = "edit_own_data"

@dataclass
class Role:
    """Base role class"""
    name: str
    permissions: set
    first_name: str = ""
    last_name: str = ""
    gender: str = ""
    birthdate: str = ""
    phone_number: str = ""
    city: str = ""
    street_name: str = ""
    house_number: str = ""
    document_type: Literal["passport", "id"] = "id"
    email: str = ""
    bsn_number: str = ""

class SuperAdministrator(Role):
    def __init__(self):
        super().__init__(
            name="SuperAdministrator",
            permissions={
                Permission.CREATE_USER,
                Permission.DELETE_USER,
                Permission.EDIT_USER,
                Permission.VIEW_REPORTS,
                Permission.MANAGE_ROLES,
                Permission.SYSTEM_CONFIG,
                Permission.VIEW_OWN_DATA,
                Permission.EDIT_OWN_DATA,
            }
        )

class Administrator(Role):
    def __init__(self):
        super().__init__(
            name="Administrator",
            permissions={
                Permission.CREATE_USER,
                Permission.EDIT_USER,
                Permission.VIEW_REPORTS,
                Permission.VIEW_OWN_DATA,
                Permission.EDIT_OWN_DATA,
            }
        )

class Employee(Role):
    def __init__(self):
        super().__init__(
            name="Employee",
            permissions={
                Permission.VIEW_OWN_DATA,
                Permission.EDIT_OWN_DATA,
            }
        )