# config.py
# ─────────────────────────────────────────────
# Application configuration settings
# ─────────────────────────────────────────────

import os

class Config:
    # Secret key used for session security – change this in production!
    SECRET_KEY = os.environ.get('SECRET_KEY', 'myislamictracker-secret-key-2024')

    # SQLite database file location (same folder as app.py)
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database.db'

    # Disable modification tracking to save memory
    SQLALCHEMY_TRACK_MODIFICATIONS = False
