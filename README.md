# 🛡️ SOC Lab – Attack Simulation, Detection & Alerting Pipeline

A hands-on Security Operations Center (SOC) lab designed to simulate real-world attack scenarios and demonstrate end-to-end detection, logging, and alerting in a segmented network environment.

This project focuses on practical SOC skills: attack simulation, network monitoring, detection engineering, and incident visibility.

---

## 🎯 Objectives

* Simulate real-world attack behavior in a controlled lab
* Capture attacker activity using a honeypot
* Detect malicious traffic using IDS rules
* Generate real-time alerts
* Visualize system activity and monitoring data

---

## 🏗️ Lab Architecture

The lab consists of four main components:

* 🔴 **Attacker** – Kali Linux (offensive machine)
* 🍯 **Honeypot (DMZ)** – Cowrie SSH honeypot (logs attacker interaction)
* 🖥️ **Main Server** – Detection & Monitoring node
* 🌐 **Router** – Ubuntu Server with iptables (network gateway)

All internal systems are isolated and access external networks only through the router, simulating a **DMZ-like segmented architecture**.

![Topology](screenshots/network-topology.png)

📄 More details: `docs/architecture.md`

---



## ⚔️ Implemented Attack Scenarios

| Scenario           | Description                   |
| ------------------ | ----------------------------- |
| Nmap Scan          | Network reconnaissance        |
| SSH Brute-force    | Credential attack on honeypot |
| Ping Flood         | Basic DoS simulation          |
| LAN Bypass Attempt | Internal network probing      |

Each scenario includes:

* Attack commands
* Logs from honeypot
* Detection results
* Alert evidence

[Open the lab scenarios and evidence](attack-simulations/)

---

## 🔍 Detection Stack

* **IDS:** Suricata (custom rule-based detection)
* **Honeypot:** Cowrie (SSH session emulation & logging)
* **Alerting:** Python script → Telegram Bot API

Example:

![Telegram Alert](screenshots/telegram-notifications/ICMP.png)

---

## Alerting quickstart

Use the lab's Linux monitoring node with Python 3, Suricata configured to write
`/var/log/suricata/fast.log`, read access to that file, and outbound HTTPS
access to Telegram. The [router](docs/router-setup.md),
[Suricata](docs/suricata-setup.md), and [Cowrie](docs/cowrie-setup.md) guides
cover the individual lab components.

From the repository root, create a Python environment and configure your lab
bot token and chat ID. Use a chat where your bot can send messages.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install requests
read -rsp 'Telegram bot token: ' TELEGRAM_TOKEN
echo
read -rp 'Telegram chat ID: ' CHAT_ID
export TELEGRAM_TOKEN CHAT_ID
python scripts/alert.py
```

Look for **SOC Alert System Online** in Telegram. The watcher then reads new
`fast.log` lines. Each alert shows the recorded log text, a keyword-based
severity label, and the time the watcher processed it. Keep the token out of
source files and logs. SQLite stores the full log lines in `alerts.db` in the
current directory and suppresses identical lines across restarts.

### Verify with a synthetic alert

Run the test from the same Python environment.

```bash
python -m unittest discover -s tests -v
```

The test feeds an identical synthetic `fast.log` line twice and checks that
the queued alert yields one Telegram request. It uses a temporary SQLite
database and a mocked HTTP call. The expected message includes **Suricata
Alert**, **INFO**, and **Synthetic lab event**.

## 📊 Monitoring

Grafana is used to visualize system-level metrics:

* CPU / Memory usage
* Network traffic
* System performance

![Grafana](screenshots/grafana-dashboard/overview.png)

> ⚠️ Note: Integration of Suricata logs into Grafana is a planned improvement (e.g., via Loki or ELK stack).

---

## 🌐 Network Design

* Segmented network (DMZ-style)
* No direct internet access for internal nodes
* Controlled routing via iptables
* Traffic inspection at the network level

📄 See: `docs/router-setup.md`

---

## 📂 Project Structure

```id="struct456"
soc-lab/
├── README.md 
├── attack-simulations/   # Lab scenarios and evidence
├── docs/                 # Configuration & setup documentation
├── rules/                # Suricata detection rules   
├── screenshots/          # Output & evidence
└── scripts/              # Alert automation (Telegram)
```

---

## 🧠 Key Skills Demonstrated

* Network segmentation & DMZ design
* Intrusion detection using Suricata
* Honeypot deployment & analysis
* Detection engineering (rule creation)
* Alert pipeline design
* SOC workflow simulation

---

## 🚀 Future Improvements

* Full log pipeline integration (Suricata → Loki/ELK → Grafana)
* Advanced detection rules (behavior-based)
* Automated attack simulation scripts
* Centralized log correlation

---