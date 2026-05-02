## 🌐 Ping Flood (Lab Scenario)

**📝 Description:**
This lab simulates a basic ICMP flood to observe system behavior under network stress in a safe environment.

**⚙️ Commands (Kali Linux):**

```bash
# Fast flood (use carefully in lab)
ping -f <lab-target-ip>

# Controlled flood
hping3 --icmp --flood <lab-target-ip>

# Safer rate-limited test
hping3 --icmp -i u1000 <lab-target-ip>
```

**🎯 Expected Outcome:**

* Increased latency
* Packet loss
* High CPU/network usage

**🏷️ Type:** Denial of Service (DoS)
