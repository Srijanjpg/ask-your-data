import os

ACCOUNTS = {
    "north_app": "North",
    "national_app": "National",
}

DB_USER = os.getenv("ASK_DATA_DB_USER", "north_app")
DB_NAME = os.getenv("PGDATABASE", "ask_your_data")

if DB_USER not in ACCOUNTS:
    raise ValueError("ASK_DATA_DB_USER must be north_app or national_app.")

SCOPE_LABEL = ACCOUNTS[DB_USER]