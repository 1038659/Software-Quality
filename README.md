# Backend System Console UI

This small console application provides a simple user interface for managing users, travellers and scooters using an SQLite database.

Files added/modified:
- `db.py`        : sqlite3 helper, initializes `app.db` and provides CRUD helpers
- `home.py`      : main console UI (roles: Super Administrator, System Administrator, Service Engineer)
- `traveler.py`  : existing traveller registration and validation logic (used by system admin)
- `scooter.py`   : existing scooter model and helpers (used by UI)

Quick start (macOS / zsh):

1. Open a terminal in this project folder.
2. Run the console UI:

```bash
python3 home.py
```

What the UI supports (console):
- Super Administrator
  - Create user (provide username and role)
  - List existing users
  - Delete a user (cannot delete built-in `superadmin`)

- System Administrator
  - Register traveller (validated by existing logic in `traveler.py`)
  - List travellers
  - Add and list scooters

- Service Engineer
  - View scooters
  - Update scooter SoC (state-of-charge)
  - Report an issue for a scooter

The database file `app.db` will be created in the project folder the first time you run the app.

If you want to reset the database, remove `app.db` and re-run `python3 home.py`.

If you find any issues or want extra features (searching, exporting, GUI), open an issue or send a patch.
