# Network Architecture

## Design philosophy

The lab replicates a real enterprise network segmentation model.
A flat network - where all machines share the same subnet - gives an
attacker who compromises one machine immediate access to everything else.
Zone isolation prevents this.

## Network zones

### WAN zone - 192.168.20.0/24
Simulates the untrusted external network. Kali Linux lives here,
representing an attacker coming from the internet. Traffic from this
zone is treated as hostile by default.

### DMZ - 10.10.10.0/24
The demilitarized zone hosts services that need to be reachable from
the outside (in this case, the honeypot). It is partially exposed to
the WAN but fully isolated from the LAN. If a DMZ server is
compromised, the attacker still cannot reach the internal network.

### LAN zone - 192.168.10.0/24
The internal network. Grafana and Suricata live here. No traffic from
the WAN reaches this zone directly under any circumstance.

## The Ubuntu router

Rather than using pfSense, the lab uses a plain Ubuntu Server 24.04
with IP forwarding enabled and iptables rules enforcing the zone policy.
This is more educational because it exposes the underlying Linux
primitives that commercial firewalls are built on.

Key settings:
- `net.ipv4.ip_forward = 1` in `/etc/sysctl.conf`
- Default `FORWARD` policy: `DROP`
- All allowed traffic is explicitly whitelisted

## Firewall policy

| Source | Destination | Verdict | Reason |
|--------|-------------|---------|--------|
| WAN | DMZ (port 22) | ALLOW | Attacker reaches honeypot |
| WAN | LAN | DROP | Attacker cannot reach defenders |
| DMZ | LAN | DROP | Compromised honeypot cannot pivot |
| LAN | DMZ | ALLOW | Grafana agent ships logs to manager |
| Any | Internet | ALLOW via NAT | Updates and rule downloads |

## VMware network adapters

| Adapter | VMware Switch | Subnet | Connected VM |
|---------|--------------|--------|--------------|
| Router ens33 | NAT (vmnet8) | DHCP | Internet access |
| Router ens34 | vmnet0 | 192.168.20.1/24 | Kali Linux |
| Router ens35 | vmnet1 | 10.10.10.1/24 | Honeypot |
| Router ens36 | vmnet2 | 192.168.10.1/24 | Main Server |