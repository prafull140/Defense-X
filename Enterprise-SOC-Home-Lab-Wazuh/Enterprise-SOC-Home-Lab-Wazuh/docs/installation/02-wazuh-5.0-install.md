# Step 2: Wazuh 5.0.0 All-in-One Installation Guide

> **Status:** `READY TO EXECUTE` *(Wazuh is NOT yet installed — live verification pending user execution)*  
> **Official Reference:** [Wazuh 5.0 Quickstart Documentation](https://documentation.wazuh.com/current/quickstart.html)  
> **Prerequisite:** Completed [01-ubuntu-vm-setup.md](01-ubuntu-vm-setup.md) (`wazuh-srv-01` running Ubuntu 26.04 LTS at `192.168.56.10`).

---

## 1. What Gets Installed?

Using the official **Wazuh 5.0.0 installation assistant**, all three central SOC components are installed and wired together with TLS certificates in ~10 minutes:

1. **Wazuh Indexer** *(OpenSearch 3)* — stores events, inventory, and runs Security Analytics detection rules.
2. **Wazuh Manager** — receives encrypted agent telemetry (`1517/TCP`), normalizes logs to WCS, and provides the REST API (`55000/TCP`).
3. **Wazuh Dashboard** *(OpenSearch Dashboards 3)* — the web SOC console (`443/TCP`) you open in your browser.

---

## 2. Pre-Install System Verification (Run Inside `wazuh-srv-01`)

Check your VM meets every official requirement before downloading anything:

```bash
# Confirm Ubuntu version (24.04 or 26.04 LTS)
lsb_release -a

# Confirm CPU cores (expect 4+)
nproc

# Confirm RAM (expect ~7.5+ GiB total)
free -h

# Confirm free disk space on root partition (expect 100+ GB free)
df -h /

# Confirm Host-Only static IP (expect 192.168.56.10)
hostname -I
```

---

## 3. Configure the Ubuntu Firewall (`ufw`)

Enable the firewall with only the ports needed for this isolated home lab:

```bash
# Allow SSH so you don't lock yourself out
sudo ufw allow 22/tcp comment 'SSH administration'

# Official Wazuh 5.0 Quickstart inbound ports:
sudo ufw allow 443/tcp comment 'Wazuh Dashboard Web UI'
sudo ufw allow 1517/tcp comment 'Wazuh 5.x Agent HTTPS channel'

# Optional: allow REST API access ONLY from your Host-Only lab subnet (for Phase 5 Python toolkit)
sudo ufw allow from 192.168.56.0/24 to any port 55000 proto tcp comment 'Wazuh Manager API (lab only)'

# Enable UFW and verify active rules
sudo ufw --force enable
sudo ufw status verbose
```

**Beginner breakdown:**
- `443/TCP`: Lets your Windows browser open `https://192.168.56.10`.
- `1517/TCP`: Lets your Windows and Linux agents securely enroll and stream logs into Wazuh 5.0.
- `55000/TCP` *(restricted to `192.168.56.0/24`)*: Lets your future Python toolkit pull live agent/alert data strictly from inside your private lab network.

> **Security Tip:** Never expose port `9200/TCP` (Indexer) publicly; leave it restricted locally unless explicitly needed later.

---

## 4. Run the Official Wazuh 5.0.0 Installation Assistant

Download the official script from Wazuh's production repository and launch the all-in-one installer:

```bash
# 1. Move to your home directory and download the official Wazuh 5.0.0 assistant
cd ~
curl -sO https://packages.wazuh.com/production/5.x/installation-assistant/wazuh-install-5.0.0.sh

# 2. Run all-in-one install (-a) and add your lab IP to the API certificate (-ap)
sudo bash ./wazuh-install-5.0.0.sh -a -ap 192.168.56.10
```

**Beginner breakdown of the flags:**
- `curl -sO <URL>`: Downloads the script quietly (`-s`) while keeping its original filename (`-O`).
- `-a`: **All-in-One** mode — automatically installs Indexer, Manager, and Dashboard on this single VM with valid internal TLS certificates.
- `-ap 192.168.56.10` *(alias for `--api-san`)*: Adds `192.168.56.10` to the Wazuh Manager API certificate and binds the API so it's reachable from your Windows host on the Host-Only subnet (needed for the Phase 5 Python toolkit).

*(Prefer running with the default localhost-only API first? You can omit `-ap 192.168.56.10` and add it later.)*

---

## 5. Save Your Generated Credentials Safely

When installation finishes (typically 5–15 minutes), look for this summary at the bottom of your terminal:

```text
INFO: --- Summary ---
INFO: You can access the web interface https://<WAZUH_ADDRESS>:443
INFO: User: admin (Wazuh dashboard login and Wazuh indexer administrator)
INFO: Password: <AUTO_GENERATED_PASSWORD>
```

> **CRITICAL SECRETS HYGIENE:**
> - Save the generated `admin` password in a **local password manager** (e.g., Bitwarden/KeePassXC) or in your local `.env` file (which is blocked by [.gitignore](../../.gitignore)).
> - **NEVER** paste real passwords into Markdown docs, screenshots, chat messages, or Git commits!
> - If you need to change or inspect component passwords later, use the official tool on the VM:
>   `sudo /usr/share/wazuh-indexer/tools/wazuh-passwords-tool.sh --help`

---

## 6. Post-Installation Verification Commands

Run these inside `wazuh-srv-01` to confirm everything is healthy:

```bash
# 1. Check all three core Wazuh services (each should show "active (running)")
sudo systemctl status wazuh-indexer --no-pager
sudo systemctl status wazuh-manager --no-pager
sudo systemctl status wazuh-dashboard --no-pager

# 2. Confirm expected network ports are listening (443, 1517, 55000, 9200)
sudo ss -tulnp | grep -E ':(443|1517|55000|9200)\s'

# 3. View the last 20 lines of the Wazuh Manager operational log (new 5.0 path!)
sudo tail -n 20 /var/wazuh-manager/logs/wazuh-manager.log

# 4. Check API log health
sudo tail -n 20 /var/wazuh-manager/logs/api.log
```

### Open the Wazuh Dashboard from Windows
1. Open your browser on Windows 11 and navigate to:
   **`https://192.168.56.10`**
2. Your browser will display a **self-signed certificate warning** — this is completely normal for a private home lab. Click **Advanced → Proceed to 192.168.56.10 (unsafe)**.
3. Sign in with username **`admin`** and the auto-generated password printed in your terminal.
4. Capture a real screenshot later (blur/redact nothing sensitive — login page & Overview never show passwords) for `screenshots/01-installation/`.

---

## 7. Take a Post-Install Snapshot!

Once all three services show `active (running)` and you can log into the Dashboard:
- In VirtualBox, select `wazuh-srv-01` → **Snapshots** → **Take** → name it **`02-wazuh-5.0-healthy`**.

---

## 8. Common Gotchas (Quick Reference)

| Symptom | Likely Cause | Quick Check / Fix |
|---|---|---|
| Cannot reach `https://192.168.56.10` from Windows | Static IP missing or UFW blocking `443/TCP` | Run `ip -br addr` and `sudo ufw status` inside VM |
| `wazuh-indexer` fails to start | Low RAM / VM allocated < 8 GB | Verify `free -h`; increase VM RAM in VirtualBox settings |
| Installer script hangs or fails download | Adapter 1 (NAT) has no internet | Run `curl -I https://packages.wazuh.com` |
| API unreachable on `55000` | `-ap 192.168.56.10` omitted during install | Check `/var/wazuh-manager/api/configuration/api.yaml` (`host` & `port`) |
| Looking for `/var/ossec/` | Old Wazuh 4.x path | Wazuh 5.0 uses `/var/wazuh-manager/` and `/etc/wazuh-manager/` |

*(A comprehensive troubleshooting guide will be added in Phase 6 at `docs/troubleshooting.md`.)*
