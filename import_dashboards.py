import os
import json
import requests

# ----------------------------
# CONFIGURATION
# ----------------------------
PROD_URL = "https://5750dff529b5.ngrok-free.app"  # Prod Superset URL
USERNAME = "admin"
PASSWORD = "admin"

IMPORT_DIR = "./"  # Path where dashboard JSONs are stored (repo root)

# Columns to check for changes
DASHBOARD_COMPARE_KEYS = ["id", "dashboard_title", "owners", "position_json", "json_metadata"]

# ----------------------------
# LOGIN & CSRF
# ----------------------------
def login():
    session = requests.Session()
    login_url = f"{PROD_URL}/api/v1/security/login"
    data = {"username": USERNAME, "password": PASSWORD, "provider": "db"}
    resp = session.post(login_url, json=data)
    resp.raise_for_status()
    token = resp.json()["access_token"]
    # Fetch CSRF token
    csrf_resp = session.get(f"{PROD_URL}/api/v1/security/csrf_token/")
    csrf_token = csrf_resp.json().get("result")
    session.headers.update({
        "Authorization": f"Bearer {token}",
        "X-CSRFToken": csrf_token,
        "Content-Type": "application/json"
    })
    print("✅ Logged into Superset Prod")
    return session

# ----------------------------
# HELPER: Compare JSON fields
# ----------------------------
def has_dashboard_changed(existing, new):
    for key in DASHBOARD_COMPARE_KEYS:
        if existing.get(key) != new.get(key):
            return True
    return False

# ----------------------------
# IMPORT DASHBOARDS
# ----------------------------
def import_dashboards(session):
    for fname in os.listdir(IMPORT_DIR):
        if not fname.startswith("dashboard_id_") or not fname.endswith(".json"):
            continue
        path = os.path.join(IMPORT_DIR, fname)
        with open(path) as f:
            dashboard_json = json.load(f)

        dashboard_id = dashboard_json.get("id")
        try:
            # Check if dashboard exists
            existing_resp = session.get(f"{PROD_URL}/api/v1/dashboard/{dashboard_id}")
            if existing_resp.status_code == 200:
                existing_dashboard = existing_resp.json()["result"]
                if not has_dashboard_changed(existing_dashboard, dashboard_json):
                    print(f"⚠ No changes, skipped: {fname}")
                    continue  # skip if nothing changed

            # POST dashboard import
            url = f"{PROD_URL}/api/v1/dashboard/import/"
            resp = session.post(url, json=dashboard_json)
            if resp.status_code in [200, 201]:
                print(f"✅ Imported dashboard: {fname}")
            else:
                print(f"❌ Failed to import {fname}: {resp.text}")
        except Exception as e:
            print(f"❌ Exception importing {fname}: {e}")

# ----------------------------
# MAIN
# ----------------------------
def main():
    session = login()
    import_dashboards(session)
    print("✅ Import process completed!")

if __name__ == "__main__":
    main()
