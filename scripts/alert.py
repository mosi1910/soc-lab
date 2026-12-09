import hashlib
import os
import sqlite3
import threading
import time
from html import escape

import requests
from datetime import datetime
from queue import Queue

TELEGRAM_TOKEN = ""
CHAT_ID        = ""
SURICATA_LOG = "/var/log/suricata/fast.log"
DB_FILE = "alerts.db"

# Queue for async sending
msg_queue = Queue()

# Reuse HTTP connection
session = requests.Session()

# ------------------ DATABASE ------------------ #

def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""CREATE TABLE IF NOT EXISTS alerts
        (id INTEGER PRIMARY KEY, hash TEXT UNIQUE,
         source TEXT, message TEXT, ts TEXT)""")
    conn.commit()
    conn.close()

def save_new_alert(alert_hash, line):
    conn = sqlite3.connect(DB_FILE)
    try:
        inserted = conn.execute(
            "INSERT OR IGNORE INTO alerts VALUES(NULL,?,?,?,?)",
            (alert_hash, "suricata", line, datetime.now().isoformat()),
        ).rowcount == 1
        conn.commit()
        return inserted
    finally:
        conn.close()


# ------------------ TELEGRAM ------------------ #

def send_alert(token, chat_id, message):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    for attempt in range(1, 4):
        try:
            response = session.post(
                url,
                data={"chat_id": chat_id, "text": message, "parse_mode": "HTML"},
                timeout=15,
            )
            response.raise_for_status()
            return
        except requests.exceptions.RequestException:
            # Request exceptions can include the bot token in the URL.
            print(f"[!] Telegram send failed ({attempt}/3)")
            if attempt < 3:
                time.sleep(2)


def send_worker(token, chat_id):
    while True:
        message = msg_queue.get()
        try:
            send_alert(token, chat_id, message)
        finally:
            msg_queue.task_done()


# ------------------ LOGIC ------------------ #

def severity(line):
    l = line.lower()
    if any(w in l for w in ["exploit","attack","malware"]): return "🔴 CRITICAL"
    if any(w in l for w in ["scan","brute","flood"]):     return "🟠 HIGH"
    if any(w in l for w in ["ssh","login","telnet"]):     return "🟡 MEDIUM"
    return "🔵 INFO"

def handle_fast_log_line(line):
    clean = line.strip()
    if not clean:
        return

    alert_hash = hashlib.sha256(clean.encode()).hexdigest()
    if save_new_alert(alert_hash, clean):
        message = (
            f"🚨 <b>Suricata Alert</b>\n"
            f"━━━━━━━━━━━━━━━━━━━\n"
            f"{severity(clean)}\n"
            f"⏰ {datetime.now().strftime('%H:%M:%S')}\n"
            f"<code>{escape(clean[:300])}</code>"
        )
        msg_queue.put(message)


def watch_suricata():
    with open(SURICATA_LOG) as f:
        f.seek(0, 2)

        while True:
            try:
                handle_fast_log_line(f.readline())
                time.sleep(0.5)

            except Exception as e:
                print(f"[ERROR] Suricata watcher crashed: {e}")
                time.sleep(2)

# ------------------ MAIN ------------------ #

if __name__ == "__main__":
    token = os.environ.get("TELEGRAM_TOKEN", "").strip()
    chat_id = os.environ.get("CHAT_ID", "").strip()
    if not token or not chat_id:
        raise SystemExit("Set TELEGRAM_TOKEN and CHAT_ID before starting the alert watcher.")
    with open(SURICATA_LOG):
        pass
    init_db()

    # Start sender thread
    threading.Thread(target=send_worker, args=(token, chat_id), daemon=True).start()

    # Safe startup message
    msg_queue.put("✅ <b>SOC Alert System Online</b>\n🛡️ Monitoring: Suricata")

    # Start log watcher
    threading.Thread(target=watch_suricata, daemon=True).start()

    while True:
        time.sleep(60)
