import requests
import json
import os

# =============================
# Superset Dashboard Exporter
# =============================

# Config
SUPERSET_HOST = "http://localhost:8090"   # Superset Dev container URL
USERNAME = "admin"
PASSWORD = "admin"
EXPORT_DIR = os.path.expanduser("~/superset_dev/superset-repo")
ALL_JSON = os.path.join(EXPORT_DIR, "all_dashboards.json")

os.makedirs(EXPORT_DIR, exist_ok=True)

def save_if_changed(file_path, data):
    """Save JSON data only if content has changed."""
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            existing_data = json.load(f)
        if existing_data == data:
            return False  # No change, skip saving
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return True

# 1️⃣ Login to Superset
login_url = f"{SUPERSET_HOST}/api/v1/security/login"
login_payload = {"username": USERNAME, "password": PASSWORD, "provider": "db", "refresh": True}

session = requests.Session()
resp = session.post(login_url, json=login_payload)
resp.raise_for_status()
access_token = resp.json()["access_token"]
session.headers.update({"Authorization": f"Bearer {access_token}"})

print("✅ Logged into Superset")

# 2️⃣ Get all dashboards
dashboards_url = f"{SUPERSET_HOST}/api/v1/dashboard/"
resp = session.get(dashboards_url)
resp.raise_for_status()
dashboards_data = resp.json().get("result", [])

# Save all dashboards in one JSON (update only if changed)
if save_if_changed(ALL_JSON, {"dashboards": dashboards_data}):
    print(f"✅ Updated all dashboards JSON at {ALL_JSON}")
else:
    print(f"ℹ️ No changes in all_dashboards.json")

# 3️⃣ Split dashboards into individual JSON files using only dashboard ID
for dash in dashboards_data:
    dash_id = dash.get("id")
    file_path = os.path.join(EXPORT_DIR, f"dashboard_id_{dash_id}.json")
    if save_if_changed(file_path, dash):
        print(f"✅ Updated dashboard JSON: dashboard_id_{dash_id}")
    else:
        print(f"ℹ️ No changes in dashboard JSON: dashboard_id_{dash_id}")

print(f"🎉 All dashboards exported individually to {EXPORT_DIR}")





# import requests
# import json
# import os

# # =============================
# # Superset Dashboard Exporter
# # =============================

# # Config
# SUPERSET_HOST = "http://localhost:8090"   # Superset Dev container URL
# USERNAME = "admin"
# PASSWORD = "admin"
# EXPORT_DIR = os.path.expanduser("~/superset_dev/superset-repo")
# ALL_JSON = os.path.join(EXPORT_DIR, "all_dashboards.json")

# os.makedirs(EXPORT_DIR, exist_ok=True)

# # 1️⃣ Login to Superset
# login_url = f"{SUPERSET_HOST}/api/v1/security/login"
# login_payload = {"username": USERNAME, "password": PASSWORD, "provider": "db", "refresh": True}

# session = requests.Session()
# resp = session.post(login_url, json=login_payload)
# resp.raise_for_status()
# access_token = resp.json()["access_token"]
# session.headers.update({"Authorization": f"Bearer {access_token}"})

# print("✅ Logged into Superset")

# # 2️⃣ Get all dashboards
# dashboards_url = f"{SUPERSET_HOST}/api/v1/dashboard/"
# resp = session.get(dashboards_url)
# resp.raise_for_status()
# dashboards_data = resp.json().get("result", [])

# # Save all dashboards in one JSON
# with open(ALL_JSON, "w", encoding="utf-8") as f:
#     json.dump({"dashboards": dashboards_data}, f, indent=2)

# print(f"✅ Exported all dashboards to {ALL_JSON}")

# # 3️⃣ Split dashboards into individual JSON files
# for dash in dashboards_data:
#     dash_title = dash.get("dashboard_title", "dashboard").replace(" ", "_")
#     file_path = os.path.join(EXPORT_DIR, f"{dash_title}.json")
#     with open(file_path, "w", encoding="utf-8") as f_out:
#         json.dump(dash, f_out, indent=2)
#     print(f"✅ Exported dashboard: {dash_title}")

# print(f"🎉 All dashboards exported individually to {EXPORT_DIR}")
