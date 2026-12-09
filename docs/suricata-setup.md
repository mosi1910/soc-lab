# 🛡️ Minimal Suricata Setup + Custom Rules

A concise, field-ready guide based strictly on the provided commands and rule set.

---

## 📦 Installation & Rule Update

Install Suricata and fetch community threat intelligence rules:

```bash
sudo apt install -y suricata
sudo suricata-update   # pulls 50,000+ community threat signatures
```

---

## ⚙️ Core Configuration

Edit the main configuration file:

```bash
/etc/suricata/suricata.yaml
```

Update the following sections:

```yaml
vars:
  address-groups:
    # Define what "home" means - your LAN and DMZ
    HOME_NET: "[192.168.10.0/24,10.10.10.0/24]"

af-packet:
  - interface: enp0s3   # Wazuh VM's only NIC
```

---

## 🚀 Start & Enable Service

```bash
sudo systemctl start suricata
sudo systemctl enable suricata
```

---

## 📊 Monitor Alerts

Watch real-time alerts:

```bash
sudo tail -f /var/log/suricata/fast.log
```

---

## 🧪 Step 03 - Custom Detection Rules

Add the following rules to your local rules file (typically `/etc/suricata/rules/local.rules`):

```rules
## Port scan detection
alert tcp any any -> $HOME_NET any \
  (flags:S; msg:"Possible SYN port scan"; \
  threshold:type both, track by_src, count 20, seconds 3; \
  sid:1000001; rev:1;)

## SSH brute force
alert tcp any any -> $HOME_NET 22 \
  (msg:"SSH brute force attempt"; \
  threshold:type both, track by_src, count 5, seconds 60; \
  sid:1000002; rev:1;)

## ICMP ping
alert icmp any any -> $HOME_NET any \
  (msg:"ICMP ping detected"; \
  sid:1000003; rev:1;)

## Telnet attempt
alert tcp any any -> $HOME_NET 23 \
  (msg:"Telnet attempt detected"; \
  sid:1000004; rev:1;)

## Nmap service detection
alert tcp any any -> $HOME_NET any \
  (msg:"Nmap service scan detected"; \
  content:"Nmap"; nocase; \
  sid:1000005; rev:1;)

## SSH to DMZ specifically
alert tcp any any -> 10.10.10.0/24 22 \
  (msg:"SSH connection attempt to DMZ honeypot"; \
  sid:1000006; rev:1;)
```

---

## 🔄 Apply Rules

After adding rules, reload Suricata:

```bash
sudo systemctl restart suricata
```

---

## ✅ Done

You now have:

* Suricata installed and running
* Community threat intelligence rules active
* Custom detection rules for scanning, brute force, and reconnaissance
* Real-time alert monitoring via `fast.log`

---
