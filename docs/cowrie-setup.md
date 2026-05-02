# 🐄 Cowrie Installation Guide (Debian-Based Systems)

A clean, structured walkthrough for installing and running Cowrie honeypot.

---

## 📦 Step 1: Install System Dependencies

Install required system packages for Python environments and build tools:

```bash
sudo apt-get update
sudo apt-get install -y \
  git \
  python3-pip \
  python3-venv \
  libssl-dev \
  libffi-dev \
  build-essential \
  libpython3-dev \
  python3-minimal \
  authbind
```

---

## 👤 Step 2: Create a Dedicated User

For security, run Cowrie under a non-root user:

```bash
sudo adduser --disabled-password cowrie
```

Follow the prompts (you can press ENTER to skip optional fields).

Switch to the new user:

```bash
sudo su - cowrie
```

---

## 📥 Step 3: Clone the Repository

Download the Cowrie source code:

```bash
git clone http://github.com/cowrie/cowrie
cd cowrie
```

---

## 🐍 Step 4: Setup Python Virtual Environment

Create a virtual environment:

```bash
python3 -m venv cowrie-env
```

Activate it:

```bash
source cowrie-env/bin/activate
```

Upgrade pip and install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

---

## ⚙️ Step 5: Configure Cowrie

Configuration files are located in:

```
cowrie/etc/
```

* `cowrie.cfg.dist` → Default config (may be overwritten)
* `cowrie.cfg` → Custom config (persistent)

To enable Telnet, create a custom config:

```ini
[telnet]
enabled = true
```

Save this as:

```
cowrie/etc/cowrie.cfg
```

---

## 🚀 Step 6: Start Cowrie

Ensure the virtual environment is active:

```bash
source cowrie-env/bin/activate
```

Start the service:

```bash
cowrie start
```

---

## 🔐 Step 7: Listen on Port 22

The SSH daemon runs on port 22 by default. Cowrie runs on port 2222 by default. To receive most traffic, Cowrie will need to listen on port 22. This requires two changes: First, If you have an existing SSHD on port 22 it will need to be moved to another port. Second, Cowrie will need to listen to requests on port 22.

### Iptables
Port redirection commands are system-wide and need to be executed as root. A firewall redirect can make your existing SSH server unreachable, remember to move the existing server to a different port number first.

The following firewall rule will forward incoming traffic on port 22 to port 2222 on Linux:

```
sudo iptables -t nat -A PREROUTING -p tcp --dport 22 -j REDIRECT --to-port 2222
```