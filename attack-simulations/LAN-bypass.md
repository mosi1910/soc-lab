## 🧭 LAN Bypass Attempt (Lab Scenario)

**📝 Description:**
This lab simulates internal network discovery and attempts to bypass LAN restrictions.

**⚙️ Commands (Kali Linux):**

```bash
# Discover hosts
netdiscover -r <network-address>

# ARP scan
arp-scan -l

# Internal scan
nmap -sS <network-address>

# Packet analysis
wireshark

# MITM simulation
ettercap -T -q -i eth0 -M arp:remote /<lab-target-ip>/ /<gateway-ip>/
```

**🎯 Expected Outcome:**

* Internal hosts discovered
* Network visibility gained
* Misconfigurations identified

**🏷️ Type:** Internal Network Probing
