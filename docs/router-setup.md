# 🌐 Ubuntu Multi-Zone Router + iptables Firewall

Turn a plain Ubuntu Server into a segmented, policy-driven router controlling WAN, LAN, and DMZ traffic.

---

## 🎯 Goal

* Build a **multi-zone router**
* Enforce **strict inter-zone firewall policies**
* Provide **NAT-based internet access** for all zones
* Isolate attacker (WAN), honeypot (DMZ), and defender (LAN)

---

## 🔌 Step 01 - Identify Network Interfaces

After booting the VM, verify all interfaces:

```bash
ip addr show
```

Expected:

* `ens33` → NAT (has IP like `10.0.2.15`)
* `ens34` → WAN (Kali)
* `ens35` → DMZ (Cowrie)
* `ens36` → LAN (Grafana)

Unconfigured interfaces will show `state DOWN`.

---

## 🧱 Step 02 - Assign Static IPs

Edit Netplan configuration:

```bash
sudo nano /etc/netplan/00-installer-config.yaml
```

Apply this configuration:

```yaml
network:
  version: 2
  ethernets:

    ens33:                        # NAT - Internet
      dhcp4: true

    ens34:                        # WAN zone (Kali attacker)
      dhcp4: no
      addresses: [192.168.20.1/24]

    ens35:                        # DMZ zone (Cowrie honeypot)
      dhcp4: no
      addresses: [10.10.10.1/24]

    ens36:                       # LAN zone (Grafana / Suricata)
      dhcp4: no
      addresses: [192.168.10.1/24]
```

Apply changes:

```bash
sudo netplan apply
ip addr show
```

---

## 🔁 Step 03 - Enable IP Forwarding

Enable routing functionality:

```bash
# Temporary
sudo sysctl -w net.ipv4.ip_forward=1

# Persistent
sudo nano /etc/sysctl.conf
```

Uncomment:

```bash
net.ipv4.ip_forward=1
```

Apply:

```bash
sudo sysctl -p
cat /proc/sys/net/ipv4/ip_forward
```

✔ Must return `1`

---

## 🔥 Step 04 - Configure iptables Firewall

### 🔐 Security Policy Overview

| Source         | Destination | Action        | Purpose                  |
| -------------- | ----------- | ------------- | ------------------------ |
| WAN → DMZ      | Port 22     | ✅ Allow       | Attacker → Cowrie        |
| WAN → LAN      | Any         | ❌ Block       | Protect defender network |
| DMZ → LAN      | Any         | ❌ Block       | Prevent lateral movement |
| LAN → DMZ      | Any         | ✅ Allow       | Grafana communication      |
| LAN → Internet | Any         | ✅ Allow       | Updates                  |
| All → Internet | Any         | ✅ Allow (NAT) | Outbound access          |

---

## ⚙️ Firewall Script

Create and run:

```bash
nano iptables-setup.sh
chmod +x iptables-setup.sh
./iptables-setup.sh
```

### 📜 Script

```bash
#!/bin/bash

# ── Flush all existing rules ─────────────────────────────────
sudo iptables -F
sudo iptables -t nat -F
sudo iptables -X

# ── Default policies ─────────────────────────────────────────
sudo iptables -P INPUT   DROP
sudo iptables -P FORWARD DROP
sudo iptables -P OUTPUT  ACCEPT

# ── Loopback ────────────────────────────────────────────────
sudo iptables -A INPUT -i lo -j ACCEPT

# ── Established connections ─────────────────────────────────
sudo iptables -A FORWARD -m state --state ESTABLISHED,RELATED -j ACCEPT
sudo iptables -A INPUT   -m state --state ESTABLISHED,RELATED -j ACCEPT

# ── SSH to router (from LAN only) ───────────────────────────
sudo iptables -A INPUT -i ens36 -p tcp --dport 22 -j ACCEPT

# ── WAN → DMZ (SSH only) ────────────────────────────────────
sudo iptables -A FORWARD -i    ens34 -o ens35 \
  -p tcp --dport 22 -m state --state NEW,ESTABLISHED -j ACCEPT

# ── WAN → LAN (BLOCK) ───────────────────────────────────────
sudo iptables -A FORWARD -i    ens34 -o ens36 -j DROP

# ── DMZ → LAN (BLOCK) ───────────────────────────────────────
sudo iptables -A FORWARD -i ens35 -o ens36 -j DROP

# ── LAN → DMZ ───────────────────────────────────────────────
sudo iptables -A FORWARD -i ens36 -o ens35 -j ACCEPT

# ── LAN → Internet ──────────────────────────────────────────
sudo iptables -A FORWARD -i ens36 -o ens33 -j ACCEPT

# ── DMZ → Internet ──────────────────────────────────────────
sudo iptables -A FORWARD -i ens35 -o ens33 -j ACCEPT

# ── WAN → Internet ──────────────────────────────────────────
sudo iptables -A FORWARD -i    ens34 -o ens33 -j ACCEPT

# ── NAT (Masquerading) ──────────────────────────────────────
sudo iptables -t nat -A POSTROUTING -o ens33 -j MASQUERADE

echo "[+] Firewall rules applied."
```

---

## 💾 Persist Firewall Rules

Install persistence package:

```bash
sudo apt install -y iptables-persistent
```

Save rules:

```bash
sudo netfilter-persistent save
```

Saved to:

```bash
/etc/iptables/rules.v4
```

✔ Automatically restored on reboot

---

## ✅ Final Result

You now have:

* A 4-interface segmented router
* Strict zone-based traffic control
* NAT-enabled internet access
* Isolated DMZ honeypot environment
* Protected LAN (defender network)

---