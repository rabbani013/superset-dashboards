import requests
import json
import os

# =============================
# Superset Dashboard Importer
# =============================

# 🔧 Config
SUPERSET_HOST = "https://5750dff529b5.ngrok-free.app"   # Prod Superset (ngrok exposed)
USERNAME = "admin"
PASSWORD = "admin"
IMPORT_DIR = os.path.expanduser("~/superset-dev/superset-repo")

# 1️⃣ Login to Superset
login_url = f"{SUPERSET_HOST}/api/v1/security/login"
login_payload = {"username": USERNAME, "password": PASSWORD, "provider": "db", "refresh": True}

session = requests.Session()
resp = session.post(login_url, json=login_payload)
resp.raise_for_status()
access_token = resp.json()["access_token"]
session.headers.update({"Authorization": f"Bearer {access_token}"})

print("✅ Logged into Superset Prod")

# 2️⃣ Loop over JSON files and import dashboards
for file_name in os.listdir(IMPORT_DIR):
    if file_name.startswith("dashboard_id_") and file_name.endswith(".json"):
        file_path = os.path.join(IMPORT_DIR, file_name)

        with open(file_path, "r", encoding="utf-8") as f:
            dashboard_data = json.load(f)

        # Superset expects list format for import
        payload = {"dashboards": [dashboard_data]}
        import_url = f"{SUPERSET_HOST}/api/v1/dashboard/import/"

        resp = session.post(import_url, json=payload)
        if resp.status_code == 200:
            print(f"✅ Imported: {file_name}")
        else:
            print(f"❌ Failed to import {file_name}: {resp.text}")
