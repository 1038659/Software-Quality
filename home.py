import sys
from db import (
    init_db,
    create_user,
    set_user_password,
    authenticate,
    list_users,
    delete_user,
    add_traveller,
    list_travellers,
    add_scooter,
    list_scooters,
    get_scooter_by_serial,
    update_scooter_soc,
    report_issue,
    export_travellers_csv,
    export_scooters_csv,
    get_traveller_by_id,
    update_traveller,
    delete_traveller,
    delete_scooter,
    update_user,
    create_backup,
    list_backups,
    create_restore_token,
    restore_backup,
    list_restore_tokens,
    revoke_restore_token,
    view_logs,
    append_log,
    get_unread_suspicious_count,
    get_unread_suspicious_entries,
    mark_suspicious_entries_read,
)
from traveler import register_traveller
from scooter import Scooter, UserRole
from datetime import datetime


def clear_screen():
    print('\n' * 2)


def main_menu():
    clear_screen()
    print("=== Backend System Main Menu ===")
    print("Choose a role to continue (enter the number or letter shown):")
    print("1 - Super Administrator    (enter '1' or 'S' or 's')")
    print("2 - System Administrator   (enter '2' or 'A' or 'a')")
    print("3 - Service Engineer       (enter '3' or 'E' or 'e')")
    print("Q - Quit                   (enter 'Q' or 'q')")
    return input("Your choice: ").strip()


def super_admin_menu():
    clear_screen()
    print("--- Super Administrator Menu ---")
    print("1 - Manage Users (create/list/delete)  (enter '1' or 'M' or 'm')")
    print("2 - Backups & Restore Tokens (create/list/revoke) (enter '2' or 'B' or 'b')")
    print("B - Back to Main Menu                  (enter 'B' or 'b')")
    print("L - Logout to login prompt             (enter 'L' or 'l')")
    return input("Your choice: ").strip()


def manage_users_menu():
    clear_screen()
    print("--- Manage Users ---")
    print("C - Create user   (enter 'C' or 'c')")
    print("L - List users    (enter 'L' or 'l')")
    print("D - Delete user   (enter 'D' or 'd')")
    print("S - Set password  (enter 'S' or 's')")
    print("B - Back          (enter 'B' or 'b')")
    return input("Your choice: ").strip()


def system_admin_menu():
    clear_screen()
    print("--- System Administrator Menu ---")
    print("1 - Register Traveller    (enter '1' or 'R' or 'r')")
    print("2 - List / Manage Travellers       (enter '2' or 'L' or 'l')")
    print("3 - Manage Scooters       (enter '3' or 'S' or 's')")
    print("4 - Manage Users (Service Engineers) (enter '4' or 'U' or 'u')")
    print("5 - Backup / Restore                 (enter '5' or 'B' or 'b')")
    print("6 - View logs                        (enter '6' or 'V' or 'v')")
    print("8 - View suspicious logs             (enter '8' or 'S' or 's')")
    print("7 - My profile (update/delete)      (enter '7' or 'P' or 'p')")
    print("B - Back to Main Menu     (enter 'B' or 'b')")
    print("L - Logout to login prompt (enter 'L' or 'l')")
    return input("Your choice: ").strip()


def manage_scooters_menu():
    clear_screen()
    print("--- Scooter Management ---")
    print("A - Add scooter     (enter 'A' or 'a')")
    print("L - List scooters   (enter 'L' or 'l')")
    print("B - Back            (enter 'B' or 'b')")
    return input("Your choice: ").strip()


def service_engineer_menu():
    clear_screen()
    print("--- Service Engineer Menu ---")
    print("1 - View scooters (enter '1' or 'V' or 'v')")
    print("2 - Update scooter attributes (SoC, location, mileage, out_of_service, maintenance) (enter '2' or 'U' or 'u')")
    print("3 - Report issue (enter '3' or 'R' or 'r')")
    print("4 - Change my password (enter '4' or 'P' or 'p')")
    print("B - Back to Main Menu (enter 'B' or 'b')")
    print("L - Logout to login prompt (enter 'L' or 'l')")
    return input("Your choice: ").strip()


def input_nonempty(prompt: str) -> str:
    while True:
        v = input(prompt).strip()
        if '\x00' in v:
            print("Input contains disallowed null byte. Please try again.")
            continue
        if v:
            return v
        print("Input cannot be empty. Please try again.")


def safe_int(prompt: str, allow_blank: bool = False, min_val: int = None, max_val: int = None):
    while True:
        v = input(prompt).strip()
        if allow_blank and v == '':
            return None
        try:
            iv = int(v)
        except Exception:
            print("Please enter a valid integer.")
            continue
        if min_val is not None and iv < min_val:
            print(f"Value must be >= {min_val}.")
            continue
        if max_val is not None and iv > max_val:
            print(f"Value must be <= {max_val}.")
            continue
        return iv


def safe_float(prompt: str, allow_blank: bool = False, min_val: float = None, max_val: float = None):
    while True:
        v = input(prompt).strip()
        if allow_blank and v == '':
            return None
        try:
            fv = float(v)
        except Exception:
            print("Please enter a valid number (float).")
            continue
        if min_val is not None and fv < min_val:
            print(f"Value must be >= {min_val}.")
            continue
        if max_val is not None and fv > max_val:
            print(f"Value must be <= {max_val}.")
            continue
        return fv


def safe_date(prompt: str, allow_blank: bool = False):
    from datetime import datetime
    while True:
        v = input(prompt).strip()
        if allow_blank and v == '':
            return None
        try:
            datetime.strptime(v, "%Y-%m-%d")
            return v
        except Exception:
            print("Please enter a valid date in YYYY-MM-DD format.")
            continue


def safe_choice_index(prompt: str, max_index: int):
    while True:
        v = input(prompt).strip()
        try:
            idx = int(v) - 1
            if idx < 0 or idx >= max_index:
                print("Selection out of range.")
                continue
            return idx
        except Exception:
            print("Please enter the number shown (e.g., '1').")
            continue


def handle_manage_users():
    while True:
        c = manage_users_menu()
        if c in ['C', 'c']:
            from users import SuperAdministrator, SystemAdministrator, ServiceEngineer, Traveler
            allowed_roles = [SuperAdministrator.__name__, SystemAdministrator.__name__, ServiceEngineer.__name__, Traveler.__name__]
            username = input_nonempty("Enter new username: ")
            from db import validate_username
            valid, why = validate_username(username)
            if not valid:
                print(f"Invalid username: {why}")
                input("Press Enter to continue...")
                continue
            print("Available roles (use exact name): " + ", ".join(allowed_roles))
            role = input_nonempty("Enter role exactly as defined above: ")
            if role not in allowed_roles:
                print(f"Invalid role '{role}'. Valid roles are: {', '.join(allowed_roles)}")
                input("Press Enter to continue...")
                continue
            pwd = input("(Optional) Set initial password (leave blank for none): ")
            if pwd:
                from db import validate_password
                okpw, why_pw = validate_password(pwd)
                if not okpw:
                    print(f"Invalid password: {why_pw}")
                    input("Press Enter to continue...")
                    continue
            ok = create_user(username, role, pwd if pwd else None)
            if ok:
                print(f"User '{username}' with role '{role}' created.")
            else:
                print(f"Failed to create user. Username may already exist or role invalid.")
            input("Press Enter to continue...")
        elif c in ['L', 'l']:
            users = list_users()
            print("\nExisting users:")
            for u in users:
                print(f"- {u['username']} ({u['role']}) created: {u['created_at']}")
            input("Press Enter to continue...")
        elif c in ['D', 'd']:
            username = input_nonempty("Enter username to delete: ")
            if username == 'superadmin':
                print("Cannot delete the built-in superadmin account.")
            else:
                ok = delete_user(username)
                print("Deleted." if ok else "User not found.")
            input("Press Enter to continue...")
        elif c in ['S', 's']:
            username = input_nonempty("Enter username to set password for: ")
            pwd = input_nonempty("Enter new password: ")
            from db import validate_password
            okpw, why_pw = validate_password(pwd)
            if not okpw:
                print(f"Invalid password: {why_pw}")
                input("Press Enter to continue...")
                continue
            ok = set_user_password(username, pwd)
            print("Password set." if ok else "User not found or password not set.")
            input("Press Enter to continue...")
        elif c in ['6', 'V', 'v']:
            logs = view_logs()
            if not logs:
                print("No logs available or log decryption not available (install cryptography).")
            else:
                print("\nLogs (most recent):")
                for l in logs:
                    print(l)
            input("Press Enter to continue...")
        elif c in ['8', 'S', 's']:
            entries = get_unread_suspicious_entries()
            if not entries:
                print("No unread suspicious entries.")
                input("Press Enter to continue...")
            else:
                print("Unread suspicious entries:")
                for e in entries:
                    print(f"{e['id']}: {e['datetime']} user:{e.get('username')} desc:{e.get('description')} info:{e.get('additional_info')}")
                sel = input("Enter comma-separated ids to mark as read (or press Enter to skip): ").strip()
                if sel:
                    ids = [int(x.strip()) for x in sel.split(',') if x.strip().isdigit()]
                    if ids:
                        mark_suspicious_entries_read(ids)
                        print("Marked as read.")
            input("Press Enter to continue...")
        elif c in ['B', 'b']:
            break
        else:
            print("Invalid choice.")


def handle_system_admin():
    while True:
        c = system_admin_menu()
        # If the sysadmin chose to logout to login prompt, return True to signal logout
        if c in ['L', 'l']:
            return True
        if c in ['1', 'R', 'r']:
            print("--- Register Traveller ---")
            data = {}
            data['first_name'] = input_nonempty("First name: ")
            data['last_name'] = input_nonempty("Last name: ")
            data['birthday'] = safe_date("Birthday (YYYY-MM-DD): ")
            data['gender'] = input_nonempty("Gender: ")
            data['street_name'] = input_nonempty("Street name: ")
            data['house_number'] = input_nonempty("House number: ")
            data['zip_code'] = input_nonempty("Zip code (format DDDDXX): ")
            data['city'] = input_nonempty("City: ")
            data['email'] = input_nonempty("Email: ")
            data['mobile_phone'] = input_nonempty("Mobile phone (8 digits): ")
            data['driving_license_number'] = input_nonempty("Driving license number: ")
            # pass through existing validation in traveler.register_traveller
            try:
                trav = register_traveller(data, 'System Administrator')
                ok = add_traveller(trav.to_dict())
                if ok:
                    print(f"Traveller {trav.first_name} {trav.last_name} registered with id {trav.customer_id}.")
                else:
                    print("Failed to save traveller (possible duplicate).")
            except Exception as e:
                print(f"Validation or save error: {e}")
            input("Press Enter to continue...")
        elif c in ['2', 'L', 'l']:
            # Traveller management (list/search/update/delete)
            while True:
                s = input("Enter search term to filter travellers by first/last/city (or press Enter to list all): ").strip()
                travs = list_travellers(s if s else None)
                print("\nRegistered travellers (most recent first):")
                for t in travs:
                    print(f"- {t['first_name']} {t['last_name']} (id: {t['customer_id']}) registered: {t['registration_date']}")
                print("Options: [U]pdate traveller, [D]elete traveller, [E]xport CSV, [B]ack")
                op = input("Choice: ").strip()
                if op.lower() == 'u':
                    cid = input_nonempty("Enter traveller customer_id to update: ")
                    tr = get_traveller_by_id(cid)
                    if not tr:
                        print("Traveller not found.")
                        input("Press Enter to continue...")
                        continue
                    fields = {}
                    v = input(f"First name ({tr.get('first_name')}): ").strip()
                    if v: fields['first_name'] = v
                    v = input(f"Last name ({tr.get('last_name')}): ").strip()
                    if v: fields['last_name'] = v
                    v = input(f"Email ({tr.get('email')}): ").strip()
                    if v: fields['email'] = v
                    if fields:
                        ok = update_traveller(cid, fields)
                        print("Updated." if ok else "Update failed.")
                    else:
                        print("No changes.")
                    input("Press Enter to continue...")
                elif op.lower() == 'd':
                    cid = input_nonempty("Enter traveller customer_id to delete: ")
                    ok = delete_traveller(cid)
                    print("Deleted." if ok else "Traveller not found.")
                    input("Press Enter to continue...")
                elif op.lower() == 'e':
                    export = input("Export results to CSV? (enter file path): ").strip()
                    if export:
                        ok = export_travellers_csv(export)
                        print("Exported to " + export if ok else "Export failed or no data to export.")
                    input("Press Enter to continue...")
                elif op.lower() == 'b':
                    break
                else:
                    print("Invalid option.")
        elif c in ['3', 'S', 's']:
            while True:
                sc = manage_scooters_menu()
                if sc in ['A', 'a']:
                    print("--- Add Scooter ---")
                    s = {}
                    s['brand'] = input_nonempty("Brand: ")
                    s['model'] = input_nonempty("Model: ")
                    s['serial_number'] = input_nonempty("Serial number (alphanumeric): ")
                    s['top_speed'] = safe_float("Top speed (km/h): ", min_val=0.0)
                    s['battery_capacity'] = safe_float("Battery capacity (kWh): ", min_val=0.0)
                    s['soc'] = safe_float("State of charge (0-100): ", min_val=0.0, max_val=100.0)
                    s['target_range_soc_min'] = safe_float("Target SOC min: ", min_val=0.0, max_val=100.0)
                    s['target_range_soc_max'] = safe_float("Target SOC max: ", min_val=0.0, max_val=100.0)
                    s['latitude'] = safe_float("Latitude: ")
                    s['longitude'] = safe_float("Longitude: ")
                    s['out_of_service'] = 0
                    s['mileage'] = safe_float("Mileage (km): ", min_val=0.0)
                    s['last_maintenance_date'] = safe_date("Last maintenance date (YYYY-MM-DD): ")
                    ok = add_scooter(s)
                    print("Scooter added." if ok else "Failed to add scooter (serial may exist).")
                    input("Press Enter to continue...")
                elif sc in ['L', 'l']:
                    sterm = input("Enter search term to filter scooters by brand/model/serial (or Enter to list all): ").strip()
                    scooters = list_scooters(sterm if sterm else None)
                    print("\nScooters:")
                    for scot in scooters:
                        print(f"- id:{scot['id']} {scot['brand']} {scot['model']} SN:{scot['serial_number']} SOC:{scot.get('soc')}")
                    export = input("Export results to CSV? (enter file path or leave blank to skip): ").strip()
                    if export:
                        ok = export_scooters_csv(export)
                        print("Exported to " + export if ok else "Export failed or no data to export.")
                    input("Press Enter to continue...")
                elif sc in ['D', 'd']:
                    serial = input_nonempty("Enter scooter serial number to delete: ")
                    ok = delete_scooter(serial)
                    print("Deleted." if ok else "Scooter not found.")
                    input("Press Enter to continue...")
                elif sc in ['B', 'b']:
                    break
                else:
                    print("Invalid choice.")
        elif c in ['B', 'b']:
            break
        else:
            print("Invalid choice. Please try again.")


def handle_service_engineer(current_user=None):
    while True:
        c = service_engineer_menu()
        # If the service engineer chose Logout, return True to signal logout
        if c in ['L', 'l']:
            return True
        if c in ['1', 'V', 'v']:
            sterm = input("Enter search term to filter scooters by brand/model/serial (or Enter to list all): ").strip()
            scooters = list_scooters(sterm if sterm else None)
            print("\nScooters:")
            for s in scooters:
                print(f"- id:{s['id']} {s['brand']} {s['model']} SN:{s['serial_number']} SOC:{s.get('soc')} Out:{bool(s.get('out_of_service'))}")
            export = input("Export results to CSV? (enter file path or leave blank to skip): ").strip()
            if export:
                ok = export_scooters_csv(export)
                print("Exported to " + export if ok else "Export failed or no data to export.")
            input("Press Enter to continue...")
        elif c in ['2', 'U', 'u']:
            serial = input_nonempty("Enter scooter serial number to update: ")
            sc = get_scooter_by_serial(serial)
            if not sc:
                print("Scooter not found.")
                input("Press Enter to continue...")
                continue
            print(f"Current values: SOC={sc.get('soc')}, lat={sc.get('latitude')}, lon={sc.get('longitude')}, mileage={sc.get('mileage')}, out_of_service={bool(sc.get('out_of_service'))}, last_maintenance_date={sc.get('last_maintenance_date')}")
            fields = {}
            v = safe_float("Enter new SoC (or leave blank to keep): ", allow_blank=True, min_val=0.0, max_val=100.0)
            if v is not None:
                fields['soc'] = v
            v = safe_float("Enter new latitude (or leave blank to keep): ", allow_blank=True)
            if v is not None:
                fields['latitude'] = v
            v = safe_float("Enter new longitude (or leave blank to keep): ", allow_blank=True)
            if v is not None:
                fields['longitude'] = v
            v = safe_float("Enter new mileage (or leave blank to keep): ", allow_blank=True, min_val=0.0)
            if v is not None:
                fields['mileage'] = v
            v = input("Set out_of_service? (y/n or leave blank to keep): ").strip().lower()
            if v == 'y':
                fields['out_of_service'] = 1
            elif v == 'n':
                fields['out_of_service'] = 0
            v = safe_date("Enter last maintenance date (YYYY-MM-DD) (or leave blank to keep): ", allow_blank=True)
            if v is not None:
                fields['last_maintenance_date'] = v
            if not fields:
                print("No changes provided.")
                input("Press Enter to continue...")
                continue
            # call DB update helper
            from db import update_scooter_fields
            ok = update_scooter_fields(serial, fields)
            print("Updated." if ok else "Scooter not found or update failed.")
            input("Press Enter to continue...")
        elif c in ['3', 'R', 'r']:
            serial = input_nonempty("Enter scooter serial number to report issue for: ")
            desc = input_nonempty("Enter issue description: ")
            reporter = input_nonempty("Your name: ")
            report_issue(serial, reporter, desc)
            print("Issue reported. Thank you.")
            input("Press Enter to continue...")
        elif c in ['4', 'P', 'p']:
            # change own password — enforce that the username matches the logged-in user
            username = input_nonempty("Enter your username (must match your logged-in account): ")
            if current_user and username != current_user:
                print("Error: Service Engineers can only change their own password.")
                input("Press Enter to continue...")
            else:
                newpwd = input_nonempty("Enter new password: ")
                from db import validate_password
                okpw, why_pw = validate_password(newpwd)
                if not okpw:
                    print(f"Invalid password: {why_pw}")
                    input("Press Enter to continue...")
                else:
                    ok = set_user_password(username, newpwd)
                    print("Password changed." if ok else "User not found or password not changed.")
                    input("Press Enter to continue...")
        elif c in ['B', 'b']:
            break
        else:
            print("Invalid choice. Please try again.")


def main():
    # initialize DB
    init_db()
    # login flow
    current_user = None
    current_role = None
    while True:
        print('\n--- Please log in ---')
        username = input("Username (or press Enter to continue as guest): ").strip()
        if username == '':
            print('Continuing as guest (limited features).')
            break
        password = input('Password: ')
        role = authenticate(username, password)
        if role:
            current_user = username
            current_role = role
            # notify unread suspicious activities to admins
            print(f'Logged in as {current_user} ({current_role})')
            if current_role in ['SystemAdministrator', 'SuperAdministrator']:
                unread = get_unread_suspicious_count()
                if unread:
                    print(f"ALERT: There are {unread} unread suspicious log entries. Choose 'View logs' in your menu to inspect.")
            break
        else:
            print('Authentication failed. Try again or press Ctrl+C to quit.')

    # If someone logged in, automatically enter their role session.
    # Loop: after a user finishes (chooses Back/Logout), return to login prompt.
    while True:
        if current_user and current_role:
            print(f"Entering session for {current_user} ({current_role})")
            if current_role == 'SuperAdministrator':
                # Super Admin can perform all admin functions
                while True:
                    sa_choice = super_admin_menu()
                    if sa_choice in ['1', 'M', 'm']:
                        handle_manage_users()
                    elif sa_choice in ['2']:
                        # Backups and restore tokens
                        print("--- Backups & Restore Tokens ---")
                        print("1 - Create backup (enter '1')")
                        print("2 - List backups (enter '2')")
                        print("3 - Create restore token for a System Admin (enter '3')")
                        print("4 - List restore tokens (enter '4')")
                        print("5 - Revoke restore token (enter '5')")
                        print("L - Logout to login prompt")
                        choice = input("Choice: ").strip()
                        if choice == '1':
                            path = create_backup()
                            print(f"Backup created: {path}" if path else "Backup failed: no DB found")
                            input("Press Enter to continue...")
                        elif choice == '2':
                            bks = list_backups()
                            print("Backups:")
                            for b in bks:
                                print("- " + b)
                            input("Press Enter to continue...")
                        elif choice == '3':
                            bps = list_backups()
                            if not bps:
                                print("No backups available. Create one first.")
                                input("Press Enter to continue...")
                            else:
                                for i, b in enumerate(bps):
                                    print(f"{i+1}. {b}")
                                idx = int(input_nonempty("Select backup number to tie token to: ")) - 1
                                if idx < 0 or idx >= len(bps):
                                    print("Invalid selection")
                                    input("Press Enter to continue...")
                                else:
                                    target = input_nonempty("Enter target System Administrator username: ")
                                    # verify the target user exists and is a SystemAdministrator
                                    users = list_users()
                                    user_map = {u['username']: u for u in users}
                                    if target not in user_map or user_map[target].get('role') != 'SystemAdministrator':
                                        print("Target user not found or not a SystemAdministrator.")
                                        input("Press Enter to continue...")
                                    else:
                                        token = create_restore_token(bps[idx], target)
                                        print(f"Restore token for {target}: {token}")
                                    input("Press Enter to continue...")
                        elif choice == '4':
                            toks = list_restore_tokens()
                            for t in toks:
                                print(f"- token:{t['token']} target:{t.get('target_username')} used:{t['used']} backup:{t['backup_path']}")
                            input("Press Enter to continue...")
                        elif choice == '5':
                            tok = input_nonempty("Enter token to revoke: ")
                            ok = revoke_restore_token(tok)
                            print("Revoked." if ok else "Token not found.")
                            input("Press Enter to continue...")
                        elif choice in ['L', 'l']:
                            # logout
                            current_user = None
                            current_role = None
                            break
                        else:
                            print("Invalid choice.")
                    elif sa_choice in ['L', 'l']:
                        # explicit logout from super admin menu
                        current_user = None
                        current_role = None
                        break
                    elif sa_choice in ['B', 'b']:
                        # back to main (logout)
                        current_user = None
                        current_role = None
                        break
                    else:
                        print("Invalid choice. Please try again.")
            elif current_role == 'System Administrator':
                # System Administrator session
                did_logout = handle_system_admin()
                # If handler returned True it means the user selected Logout
                if did_logout:
                    current_user = None
                    current_role = None
                else:
                    # returned normally (e.g., Back pressed), also logout back to login
                    current_user = None
                    current_role = None
            elif current_role == 'Service Engineer':
                did_logout = handle_service_engineer(current_user=current_user)
                if did_logout:
                    current_user = None
                    current_role = None
                else:
                    current_user = None
                    current_role = None
            else:
                print('Unknown role. Logging out.')
                current_user = None
                current_role = None
        else:
            # No user logged in -> show login prompt again
            # re-run top-level login loop
            while True:
                print('\n--- Please log in ---')
                username = input("Username (or press Enter to continue as guest): ").strip()
                if username == '':
                    print('Continuing as guest (limited features).')
                    break
                password = input('Password: ')
                role = authenticate(username, password)
                if role:
                    current_user = username
                    current_role = role
                    # notify unread suspicious activities to admins
                    print(f'Logged in as {current_user} ({current_role})')
                    if current_role in ['SystemAdministrator', 'SuperAdministrator']:
                        unread = get_unread_suspicious_count()
                        if unread:
                            print(f"ALERT: There are {unread} unread suspicious log entries. Choose 'View logs' in your menu to inspect.")
                    break
                else:
                    print('Authentication failed. Try again or press Ctrl+C to quit.')


if __name__ == "__main__":
    main()