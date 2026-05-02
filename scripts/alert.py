import json, time, sqlite3, threading, requests, hashlib
from datetime import datetime
from queue import Queue

TELEGRAM_TOKEN = ""
CHAT_ID        = ""
SURICATA_LOG   = "/var/log/suricata/fast.log"
DB_FILE        = "alerts.db"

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

def is_dup(h):
    conn = sqlite3.connect(DB_FILE)
    r = conn.execute("SELECT id FROM alerts WHERE hash=?", (h,)).fetchone()
    conn.close()
    return r is not None

def save(h, src, msg):
    conn = sqlite3.connect(DB_FILE)
    conn.execute("INSERT OR IGNORE INTO alerts VALUES(NULL,?,?,?,?)",
                 (h, src, msg, datetime.now().isoformat()))
    conn.commit()
    conn.close()

# ------------------ TELEGRAM ------------------ #

def send_worker():
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

    while True:
        msg = msg_queue.get()

        for attempt in range(3):
            try:
                session.post(
                    url,
                    data={
                        "chat_id": CHAT_ID,
                        "text": msg,
                        "parse_mode": "HTML"
                    },
                    timeout=15
                )
                break

            except requests.exceptions.RequestException as e:
                print(f"[!] Send failed ({attempt+1}/3): {e}")
                time.sleep(2)

        msg_queue.task_done()

# ------------------ LOGIC ------------------ #

def severity(line):
    l = line.lower()
    if any(w in l for w in ["exploit","attack","malware"]): return "🔴 CRITICAL"
    if any(w in l for w in ["scan","brute","flood"]):     return "🟠 HIGH"
    if any(w in l for w in ["ssh","login","telnet"]):     return "🟡 MEDIUM"
    return "🔵 INFO"

def watch_suricata():
    with open(SURICATA_LOG) as f:
        f.seek(0, 2)

        while True:
            try:
                line = f.readline()

                if line and line.strip():
                    clean = line.strip()

                    # Stable hash (fixes duplicate issue)
                    h = hashlib.sha256(clean.encode()).hexdigest()

                    if not is_dup(h):
                        msg = (f"🚨 <b>Suricata Alert</b>\n"
                               f"━━━━━━━━━━━━━━━━━━━\n"
                               f"{severity(clean)}\n"
                               f"⏰ {datetime.now().strftime('%H:%M:%S')}\n"
                               f"<code>{clean[:300]}</code>")

                        msg_queue.put(msg)
                        save(h, "suricata", clean)

                time.sleep(0.5)

            except Exception as e:
                print(f"[ERROR] Suricata watcher crashed: {e}")
                time.sleep(2)

# ------------------ MAIN ------------------ #

if __name__ == "__main__":
    init_db()

    # Start sender thread
    threading.Thread(target=send_worker, daemon=True).start()

    # Safe startup message
    msg_queue.put("✅ <b>SOC Alert System Online</b>\n🛡️ Monitoring: Suricata")

    # Start log watcher
    threading.Thread(target=watch_suricata, daemon=True).start()

    while True:
        time.sleep(60)