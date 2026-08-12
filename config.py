"""
Configuration for the GSM Assignment Alert System.

Fill in CLIENT_ID and TENANT_ID after registering an app in the
Azure Portal (https://portal.azure.com -> App registrations -> New registration).

Required Graph API delegated permissions to grant on the app registration:
    - User.Read
    - Tasks.Read           (Microsoft To Do)
    - Tasks.ReadWrite      (only if you want the app to mark tasks complete)
Redirect URI to register (Web platform): http://localhost:5000/callback
"""

import os

# ---- Azure AD / Microsoft Graph ----
CLIENT_ID = os.environ.get("MS_CLIENT_ID", "PASTE-YOUR-CLIENT-ID-HERE")
CLIENT_SECRET = os.environ.get("MS_CLIENT_SECRET", "")  # only needed if using confidential client flow
TENANT_ID = os.environ.get("MS_TENANT_ID", "common")  # 'common' allows any Microsoft account
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
REDIRECT_PATH = "/callback"
REDIRECT_URI = os.environ.get("MS_REDIRECT_URI", "http://localhost:5000/callback")
SCOPES = ["User.Read", "Tasks.Read"]

# ---- Flask ----
FLASK_SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", os.urandom(24).hex())
HOST = "0.0.0.0"
PORT = 5000

# ---- Database ----
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "alert_system.db")

# ---- Scheduler ----
# (hour, minute) tuples. Weekday and weekend schedules differ per the spec.
WEEKDAY_TIMES = [(11, 1), (18, 0), (20, 45)]
WEEKEND_TIMES = [(10, 0), (18, 0), (20, 45)]

# ---- Termux ----
# Set to False to dry-run (print instead of actually calling/speaking) when
# developing outside Termux, e.g. on a laptop.
TERMUX_LIVE = os.environ.get("TERMUX_LIVE", "1") == "1"
