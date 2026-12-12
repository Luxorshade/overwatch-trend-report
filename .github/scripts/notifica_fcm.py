"""Manda via Firebase Cloud Messaging la push del report più recente di data/index.json.

La push va all'argomento "report-settimanale", a cui l'app si iscrive da sola.
Se il primo report dell'indice era già lo stesso prima di questo push, non manda nulla
(evita doppioni quando si corregge solo un testo). Con un avvio manuale la manda sempre.
"""
import json
import os
import subprocess
import sys

import google.auth.transport.requests
import requests
from google.oauth2 import service_account

TOPIC = "report-settimanale"
INDEX = "data/index.json"


def first_report(text):
    reports = json.loads(text).get("reports", [])
    return reports[0] if reports else None


def previous_first_id():
    before = os.environ.get("BEFORE_SHA", "")
    if not before or set(before) == {"0"}:
        return None
    try:
        old = subprocess.run(
            ["git", "show", f"{before}:{INDEX}"], capture_output=True, text=True, check=True
        ).stdout
        rep = first_report(old)
        return rep["id"] if rep else None
    except (subprocess.CalledProcessError, ValueError, KeyError):
        return None


def main():
    secret = os.environ.get("FIREBASE_SERVICE_ACCOUNT", "").strip()
    if not secret:
        print("Secret FIREBASE_SERVICE_ACCOUNT mancante: nessuna push inviata.")
        return 0

    with open(INDEX, encoding="utf-8") as f:
        latest = first_report(f.read())
    if not latest:
        print("Nessun report nell'indice.")
        return 0

    if os.environ.get("EVENT_NAME") != "workflow_dispatch" and previous_first_id() == latest["id"]:
        print(f"Il report {latest['id']} era già il più recente: nessuna push.")
        return 0

    info = json.loads(secret)
    creds = service_account.Credentials.from_service_account_info(
        info, scopes=["https://www.googleapis.com/auth/firebase.messaging"]
    )
    creds.refresh(google.auth.transport.requests.Request())

    message = {
        "message": {
            "topic": TOPIC,
            # Solo "data": così è l'app a mostrare la notifica e rispetta l'interruttore nelle Impostazioni
            "data": {
                "id": str(latest["id"]),
                "week": str(latest.get("week", latest["id"])),
                "summary": str(latest.get("summary", ""))[:1500],
            },
            "android": {"priority": "HIGH", "ttl": "604800s"},
        }
    }
    if os.environ.get("EVENT_NAME") == "workflow_dispatch":
        # Prova manuale: l'app la mostra anche se il report è già stato visto
        message["message"]["data"]["test"] = "1"
    url = f"https://fcm.googleapis.com/v1/projects/{info['project_id']}/messages:send"
    resp = requests.post(
        url, json=message, headers={"Authorization": f"Bearer {creds.token}"}, timeout=30
    )
    if resp.status_code != 200:
        print(f"Errore FCM {resp.status_code}: {resp.text}")
        return 1
    print(f"Push inviata per il report {latest['id']}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
