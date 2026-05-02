## 🛰️ Nmap Scan (Lab Scenario)

**📝 Description:**
This lab simulates network reconnaissance using Nmap within a controlled environment. The goal is to identify open ports, services, and host information.

**⚙️ Commands (Kali Linux):**

```bash
# Basic scan
nmap <lab-target-ip>

# Service/version detection
nmap -sV <lab-target-ip>

# Full port scan
nmap -p- <lab-target-ip>

# Aggressive scan
nmap -A <lab-target-ip>
```

**🎯 Expected Outcome:**

* Open ports discovered
* Services and versions identified
* Basic OS/network insights

**🏷️ Type:** Reconnaissance
