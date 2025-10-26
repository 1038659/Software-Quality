import sqlite3
from typing import Optional, Dict, Any, List
import os
import hashlib
import secrets
import csv
import shutil
from datetime import datetime
import json
import base64
from typing import Tuple

# encrypted logs setup
LOG_KEY_PATH = os.path.join(os.path.dirname(__file__), 'log.key')
ENC_LOG_PATH = os.path.join(os.path.dirname(__file__), 'app.log.enc')

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except Exception:
    AESGCM = None

DB_PATH = os.path.join(os.path.dirname(__file__), 'app.db')

# Canonical role names used across the DB and UI
CANONICAL_ROLES = {
    'superadministrator': 'SuperAdministrator',
    'super administrator': 'SuperAdministrator',
    'super_admin': 'SuperAdministrator',
    'systemadministrator': 'SystemAdministrator',
    'system administrator': 'SystemAdministrator',
    'system_admin': 'SystemAdministrator',
    'serviceengineer': 'ServiceEngineer',
    'service engineer': 'ServiceEngineer',
    'service_engineer': 'ServiceEngineer',
    'traveler': 'Traveler',
    'traveller': 'Traveler',
    'travel er': 'Traveler'
}


def normalize_role(role: Optional[str]) -> Optional[str]:
    if role is None:
        return None
    key = role.strip().lower()
    return CANONICAL_ROLES.get(key, role)


def get_connection(path: str = None):
    if path is None:
        path = DB_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_column(cur, table: str, column: str, definition: str):
    # validate identifier inputs to avoid injection when formatting SQL identifiers
    import re
    def _validate_identifier(name: str) -> bool:
        # allow letters, digits and underscore, starting with letter or underscore
        return bool(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name))

    if not _validate_identifier(table):
        raise ValueError(f"Invalid table name: {table}")
    if not _validate_identifier(column):
        raise ValueError(f"Invalid column name: {column}")
    # basic sanitization of definition (allow typical SQL type definitions and constraints)
    if not isinstance(definition, str) or not re.fullmatch(r"[A-Za-z0-9_\s\(\),]+", definition):
        raise ValueError(f"Invalid column definition: {definition}")

    # Use validated identifiers when executing PRAGMA/ALTER commands
    cur.execute(f"PRAGMA table_info('{table}')")
    cols = [r['name'] for r in cur.fetchall()]
    if column not in cols:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def init_db(path: str = None):
    """Create database and tables if they do not exist. Adds missing columns for migrations."""
    conn = get_connection(path)
    cur = conn.cursor()

    # users table includes optional password_hash and salt for simple auth
    cur.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        role TEXT NOT NULL,
        created_at TEXT DEFAULT (datetime('now'))
    )
    ''')
    # add password columns if missing
    _ensure_column(cur, 'users', 'password_hash', 'TEXT')
    _ensure_column(cur, 'users', 'salt', 'TEXT')

    # travellers table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS travellers (
        customer_id TEXT PRIMARY KEY,
        registration_date TEXT,
        first_name TEXT,
        last_name TEXT,
        birthday TEXT,
        gender TEXT,
        street_name TEXT,
        house_number TEXT,
        zip_code TEXT,
        city TEXT,
        email TEXT,
        mobile_phone TEXT,
        driving_license_number TEXT,
        registered_by TEXT
    )
    ''')

    # scooters table (basic fields for the assignment)
    cur.execute('''
    CREATE TABLE IF NOT EXISTS scooters (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        brand TEXT,
        model TEXT,
        serial_number TEXT UNIQUE,
        top_speed REAL,
        battery_capacity REAL,
        soc REAL,
        target_range_soc_min REAL,
        target_range_soc_max REAL,
        latitude REAL,
        longitude REAL,
        out_of_service INTEGER DEFAULT 0,
        mileage REAL,
        last_maintenance_date TEXT
    )
    ''')

    # issues table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS issues (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scooter_id INTEGER,
        reported_by TEXT,
        description TEXT,
        created_at TEXT DEFAULT (datetime('now'))
    )
    ''')

    conn.commit()

    # ensure there's at least one super administrator (use canonical role name)
    cur.execute("SELECT COUNT(*) as c FROM users WHERE role = ?", ('SuperAdministrator',))
    row = cur.fetchone()
    if row and row['c'] == 0:
        # create default superadmin without password (instructors can create credentials)
        cur.execute("INSERT OR IGNORE INTO users (username, role) VALUES (?, ?)",
                    ("superadmin", 'SuperAdministrator'))
        conn.commit()

    conn.close()


def _hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    """
    Derive a password hash using PBKDF2-HMAC-SHA256. Returns (hash_hex, salt_hex).
    If salt is provided it's expected to be hex string; otherwise a new random salt is generated.
    """
    iterations = 200_000
    if salt is None:
        salt_bytes = secrets.token_bytes(16)
        salt = salt_bytes.hex()
    else:
        # salt stored as hex
        salt_bytes = bytes.fromhex(salt)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt_bytes, iterations)
    return dk.hex(), salt


def validate_username(username: str) -> Tuple[bool, Optional[str]]:
    """Validate username against rules:
    - unique (case-insensitive)
    - length between 8 and 10 characters inclusive
    - starts with a letter or underscore
    - allowed chars: letters, numbers, underscore, apostrophe, period
    Returns (True, None) if valid, else (False, error_message)
    """
    if not isinstance(username, str):
        return False, "Username must be a string."
    # reject null bytes which can cause issues when stored or used in comparisons
    if '\x00' in username:
        return False, "Username contains disallowed null byte."
    uname = username.strip()
    if len(uname) < 8:
        return False, "Username must be at least 8 characters long."
    if len(uname) > 10:
        return False, "Username must be no longer than 10 characters."
    import re
    # starts with letter or underscore, allowed chars letters, digits, underscore, apostrophe, period
    pattern = r"^[A-Za-z_][A-Za-z0-9_\.']{7,9}$"
    if not re.fullmatch(pattern, uname):
        return False, "Username must start with a letter or underscore and contain only letters, digits, underscores (_), apostrophes (') or periods (.)."
    # uniqueness (case-insensitive)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) as c FROM users WHERE lower(username) = lower(?)", (uname,))
    row = cur.fetchone()
    conn.close()
    if row and row['c'] > 0:
        return False, "Username already exists (case-insensitive)."
    return True, None


def validate_password(password: str) -> Tuple[bool, Optional[str]]:
    """Validate password rules:
    - length between 12 and 30
    - allowed chars: letters, digits, and special set
    - must contain at least one lowercase, one uppercase, one digit, one special char
    """
    if not isinstance(password, str):
        return False, "Password must be a string."
    if '\x00' in password:
        return False, "Password contains disallowed null byte."
    pw = password
    if len(pw) < 12:
        return False, "Password must be at least 12 characters long."
    if len(pw) > 30:
        return False, "Password must be no longer than 30 characters."
    # allowed special characters (as specified)
    special = set("~!@#$%&_-+=`|\\(){}[]:;'<>,.?/")
    has_lower = any(c.islower() for c in pw)
    has_upper = any(c.isupper() for c in pw)
    has_digit = any(c.isdigit() for c in pw)
    has_special = any((not c.isalnum()) and (c in special) for c in pw)
    if not has_lower:
        return False, "Password must contain at least one lowercase letter."
    if not has_upper:
        return False, "Password must contain at least one uppercase letter."
    if not has_digit:
        return False, "Password must contain at least one digit."
    if not has_special:
           return False, "Password must contain at least one special character (e.g. ~!@#$%&_-+=`|\\(){}[]:;'<>.,?/)."
    # ensure all characters are allowed
    for c in pw:
        if c.isalnum():
            continue
        if c not in special:
            return False, f"Character '{c}' is not allowed in password."
    return True, None


def validate_email(email: str) -> Tuple[bool, Optional[str]]:
    import re
    if not isinstance(email, str):
        return False, "Email must be a string."
    if '\x00' in email:
        return False, "Email contains disallowed null byte."
    # simple RFC-like check (not fully RFC-compliant but good enough for app-level validation)
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    if not re.fullmatch(pattern, email):
        return False, "Email address looks invalid."
    return True, None


def create_user(username: str, role: str, password: Optional[str] = None) -> bool:
    # validate username first
    ok, err = validate_username(username)
    if not ok:
        # do not attempt insert if invalid
        return False
    # normalize role name to canonical form
    role_norm = normalize_role(role)
    conn = get_connection()
    cur = conn.cursor()
    try:
        if password is None:
            cur.execute("INSERT INTO users (username, role) VALUES (?, ?)", (username, role_norm))
        else:
            password_hash, salt = _hash_password(password)
            cur.execute("INSERT INTO users (username, role, password_hash, salt) VALUES (?, ?, ?, ?)",
                        (username, role_norm, password_hash, salt))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def set_user_password(username: str, password: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    password_hash, salt = _hash_password(password)
    cur.execute("UPDATE users SET password_hash = ?, salt = ? WHERE username = ?",
                (password_hash, salt, username))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


def authenticate(username: str, password: str) -> Optional[str]:
    # special-case hard-coded superadmin credentials
    # NOTE: hard-coded default credential is retained for compatibility but returns canonical role
    if username == 'superadmin' and password == 'adminpass':
        return 'SuperAdministrator'

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT role, password_hash, salt FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    stored_hash = row['password_hash']
    salt = row['salt']
    # do not allow login if no password is set
    if not stored_hash or not salt:
        return None
    test_hash, _ = _hash_password(password, salt)
    if test_hash == stored_hash:
        return row['role']
    return None


def list_users() -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, username, role, created_at FROM users ORDER BY id")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def delete_user(username: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


def add_traveller(trav: Dict[str, Any]) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute('''
        INSERT INTO travellers (
            customer_id, registration_date, first_name, last_name, birthday, gender,
            street_name, house_number, zip_code, city, email, mobile_phone,
            driving_license_number, registered_by
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            trav.get('customer_id'), trav.get('registration_date'), trav.get('first_name'),
            trav.get('last_name'), trav.get('birthday'), trav.get('gender'),
            trav.get('street_name'), trav.get('house_number'), trav.get('zip_code'),
            trav.get('city'), trav.get('email'), trav.get('mobile_phone'),
            trav.get('driving_license_number'), trav.get('registered_by')
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_traveller_by_id(customer_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM travellers WHERE customer_id = ?", (customer_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def update_traveller(customer_id: str, fields: Dict[str, Any]) -> bool:
    if not fields:
        return False
    allowed = set([
        'first_name', 'last_name', 'birthday', 'gender', 'street_name', 'house_number',
        'zip_code', 'city', 'email', 'mobile_phone', 'driving_license_number', 'registered_by'
    ])
    updates = []
    params = []
    for k, v in fields.items():
        if k in allowed:
            updates.append(f"{k} = ?")
            params.append(v)
    if not updates:
        return False
    params.append(customer_id)
    sql = f"UPDATE travellers SET {', '.join(updates)} WHERE customer_id = ?"
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, tuple(params))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


def delete_traveller(customer_id: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM travellers WHERE customer_id = ?", (customer_id,))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


def list_travellers(search: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    if search:
        q = f"%{search}%"
        cur.execute("SELECT * FROM travellers WHERE first_name LIKE ? OR last_name LIKE ? OR city LIKE ? ORDER BY registration_date DESC",
                    (q, q, q))
    else:
        cur.execute("SELECT * FROM travellers ORDER BY registration_date DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def add_scooter(s: Dict[str, Any]) -> bool:
    # Basic validation
    serial = s.get('serial_number')
    if not serial or '\x00' in serial:
        return False
    # SoC must be between 0 and 100
    soc = s.get('soc')
    try:
        if soc is None:
            return False
        socv = float(soc)
        if socv < 0 or socv > 100:
            return False
    except Exception:
        return False
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute('''
        INSERT INTO scooters (brand, model, serial_number, top_speed, battery_capacity, soc,
                              target_range_soc_min, target_range_soc_max, latitude, longitude,
                              out_of_service, mileage, last_maintenance_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            s.get('brand'), s.get('model'), s.get('serial_number'), s.get('top_speed'),
            s.get('battery_capacity'), s.get('soc'), s.get('target_range_soc_min'),
            s.get('target_range_soc_max'), s.get('latitude'), s.get('longitude'),
            int(s.get('out_of_service', 0)), s.get('mileage'), s.get('last_maintenance_date')
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def list_scooters(search: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    if search:
        q = f"%{search}%"
        cur.execute("SELECT * FROM scooters WHERE brand LIKE ? OR model LIKE ? OR serial_number LIKE ? ORDER BY id",
                    (q, q, q))
    else:
        cur.execute("SELECT * FROM scooters ORDER BY id")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_scooter_by_serial(serial: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM scooters WHERE serial_number = ?", (serial,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def update_scooter_soc(serial: str, soc: float) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE scooters SET soc = ? WHERE serial_number = ?", (soc, serial))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


def update_scooter_fields(serial: str, fields: Dict[str, Any]) -> bool:
    """Update arbitrary scooter fields provided in the fields dict for a scooter identified by serial_number.
    Only fields that exist in the table should be passed. Returns True if rows were updated.
    """
    if not fields:
        return False
    allowed = {
        'brand', 'model', 'top_speed', 'battery_capacity', 'soc',
        'target_range_soc_min', 'target_range_soc_max', 'latitude', 'longitude',
        'out_of_service', 'mileage', 'last_maintenance_date'
    }
    updates = []
    params = []
    for k, v in fields.items():
        if k in allowed:
            updates.append(f"{k} = ?")
            params.append(v)
            # additional validation for SoC range
            if k == 'soc':
                try:
                    sv = float(v)
                    if sv < 0 or sv > 100:
                        return False
                except Exception:
                    return False
    if not updates:
        return False
    params.append(serial)
    sql = f"UPDATE scooters SET {', '.join(updates)} WHERE serial_number = ?"
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, tuple(params))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


def report_issue(scooter_serial: str, reported_by: str, description: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    # resolve scooter id
    cur.execute("SELECT id FROM scooters WHERE serial_number = ?", (scooter_serial,))
    row = cur.fetchone()
    scooter_id = row['id'] if row else None
    cur.execute("INSERT INTO issues (scooter_id, reported_by, description) VALUES (?, ?, ?)",
                (scooter_id, reported_by, description))
    conn.commit()
    conn.close()
    return True


def delete_scooter(serial: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM scooters WHERE serial_number = ?", (serial,))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


def update_user(username: str, new_username: Optional[str] = None, new_role: Optional[str] = None) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    updates = []
    params = []
    if new_username:
        updates.append("username = ?")
        params.append(new_username)
    if new_role:
        updates.append("role = ?")
        params.append(normalize_role(new_role))
    if not updates:
        conn.close()
        return False
    params.append(username)
    sql = f"UPDATE users SET {', '.join(updates)} WHERE username = ?"
    cur.execute(sql, tuple(params))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


# Backup and restore helpers
BACKUP_DIR = os.path.join(os.path.dirname(__file__), 'backups')


def create_backup() -> Optional[str]:
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    src = DB_PATH
    if not os.path.exists(src):
        return None
    dest = os.path.join(BACKUP_DIR, f'app.db.backup.{timestamp}.db')
    shutil.copy2(src, dest)
    return dest


def list_backups() -> List[str]:
    if not os.path.isdir(BACKUP_DIR):
        return []
    files = [os.path.join(BACKUP_DIR, f) for f in os.listdir(BACKUP_DIR) if f.startswith('app.db.backup')]
    files.sort(reverse=True)
    return files


def init_restore_tokens_table():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS restore_tokens (
        token TEXT PRIMARY KEY,
        backup_path TEXT,
        target_username TEXT,
        used INTEGER DEFAULT 0,
        created_at TEXT DEFAULT (datetime('now'))
    )
    ''')
    conn.commit()
    conn.close()


def create_restore_token(backup_path: str, target_username: str) -> Optional[str]:
    if not os.path.exists(backup_path):
        return None
    init_restore_tokens_table()
    token = secrets.token_urlsafe(16)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO restore_tokens (token, backup_path, target_username, used) VALUES (?, ?, ?, 0)", (token, backup_path, target_username))
    conn.commit()
    conn.close()
    return token


def restore_backup(backup_path: str, token: str, actor_username: Optional[str] = None) -> bool:
    init_restore_tokens_table()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT used, backup_path, target_username FROM restore_tokens WHERE token = ?", (token,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return False
    if row['used']:
        conn.close()
        return False
    if os.path.abspath(row['backup_path']) != os.path.abspath(backup_path):
        conn.close()
        return False
    # check actor username matches target
    if actor_username and row['target_username'] and actor_username != row['target_username']:
        conn.close()
        return False
    # perform restore by copying backup over DB_PATH
    try:
        shutil.copy2(backup_path, DB_PATH)
    except Exception:
        conn.close()
        return False
    cur.execute("UPDATE restore_tokens SET used = 1 WHERE token = ?", (token,))
    conn.commit()
    conn.close()
    return True


def list_restore_tokens() -> List[Dict[str, Any]]:
    init_restore_tokens_table()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT token, backup_path, target_username, used, created_at FROM restore_tokens ORDER BY created_at DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def revoke_restore_token(token: str) -> bool:
    init_restore_tokens_table()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM restore_tokens WHERE token = ?", (token,))
    changed = cur.rowcount
    conn.commit()
    conn.close()
    return changed > 0


# Simple logging helpers
LOG_PATH = os.path.join(os.path.dirname(__file__), 'app.log')


def append_log(message: str) -> None:
    # legacy plain log append replaced by encrypted structured log entry
    add_log_entry(username=None, description=message, additional_info=None, suspicious=False)


def _ensure_log_key() -> Optional[bytes]:
    if AESGCM is None:
        return None
    if os.path.exists(LOG_KEY_PATH):
        with open(LOG_KEY_PATH, 'rb') as fh:
            return fh.read()
    # generate and persist a key
    key = AESGCM.generate_key(bit_length=128)
    with open(LOG_KEY_PATH, 'wb') as fh:
        fh.write(key)
    # attempt to restrict permissions
    try:
        os.chmod(LOG_KEY_PATH, 0o600)
    except Exception:
        pass
    return key


def _encrypt_blob(key: bytes, plaintext: bytes) -> bytes:
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ct = aesgcm.encrypt(nonce, plaintext, None)
    return base64.b64encode(nonce + ct)


def _decrypt_blob(key: bytes, blob: bytes) -> Optional[bytes]:
    try:
        raw = base64.b64decode(blob)
        nonce = raw[:12]
        ct = raw[12:]
        aesgcm = AESGCM(key)
        pt = aesgcm.decrypt(nonce, ct, None)
        return pt
    except Exception:
        return None


def _read_logs_encrypted() -> List[Dict[str, Any]]:
    # returns list of log entries (dict)
    if AESGCM is None:
        # fallback: if cryptography not available, return empty list
        return []
    key = _ensure_log_key()
    if not key or not os.path.exists(ENC_LOG_PATH):
        return []
    with open(ENC_LOG_PATH, 'rb') as fh:
        blob = fh.read()
    pt = _decrypt_blob(key, blob)
    if pt is None:
        return []
    try:
        data = json.loads(pt.decode('utf-8'))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _write_logs_encrypted(entries: List[Dict[str, Any]]) -> bool:
    if AESGCM is None:
        return False
    key = _ensure_log_key()
    if not key:
        return False
    blob = json.dumps(entries, ensure_ascii=False).encode('utf-8')
    ct = _encrypt_blob(key, blob)
    with open(ENC_LOG_PATH, 'wb') as fh:
        fh.write(ct)
    try:
        os.chmod(ENC_LOG_PATH, 0o600)
    except Exception:
        pass
    return True


def add_log_entry(username: Optional[str], description: str, additional_info: Optional[str] = None, suspicious: bool = False) -> None:
    """Add a structured log entry into encrypted log store."""
    entries = _read_logs_encrypted()
    idx = (entries[-1]['id'] + 1) if entries else 1
    entry = {
        'id': idx,
        'datetime': datetime.now().isoformat(),
        'username': username,
        'description': description,
        'additional_info': additional_info,
        'suspicious': bool(suspicious),
        'read': False
    }
    entries.append(entry)
    _write_logs_encrypted(entries)


def get_unread_suspicious_count() -> int:
    entries = _read_logs_encrypted()
    return sum(1 for e in entries if e.get('suspicious') and not e.get('read'))


def get_unread_suspicious_entries() -> List[Dict[str, Any]]:
    entries = _read_logs_encrypted()
    return [e for e in entries if e.get('suspicious') and not e.get('read')]


def mark_suspicious_entries_read(entry_ids: List[int]) -> None:
    entries = _read_logs_encrypted()
    idset = set(entry_ids)
    changed = False
    for e in entries:
        if e.get('id') in idset:
            e['read'] = True
            changed = True
    if changed:
        _write_logs_encrypted(entries)


def view_logs(lines: int = 200) -> List[str]:
    # return decrypted structured logs as formatted strings
    entries = _read_logs_encrypted()
    out = []
    for e in entries[-lines:]:
        out.append(f"{e['id']} {e['datetime']} {e.get('username')} {e['description']} {e.get('additional_info')} Suspicious:{e.get('suspicious')} Read:{e.get('read')}")
    return out


def view_logs(lines: int = 200) -> List[str]:
    if not os.path.exists(LOG_PATH):
        return []
    with open(LOG_PATH, 'r', encoding='utf-8') as fh:
        all_lines = fh.readlines()
    return [l.rstrip('\n') for l in all_lines[-lines:]]


def export_travellers_csv(path: str) -> bool:
    rows = list_travellers()
    if not rows:
        return False
    keys = list(rows[0].keys())
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=keys)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    return True


def export_scooters_csv(path: str) -> bool:
    rows = list_scooters()
    if not rows:
        return False
    keys = list(rows[0].keys())
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=keys)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)
    return True
