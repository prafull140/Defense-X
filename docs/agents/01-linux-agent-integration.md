# Linux Endpoint Agent Integration Guide (Wazuh 5.0)

> **Status:** `DOCS READY` *(Live agent enrollment pending Phase 2 server deployment)*  
> **Official Reference:** [Wazuh 5.0 Agent Installation (Linux)](https://documentation.wazuh.com/current/installation-guide/wazuh-agent/index.html)  
> **Target Endpoint:** `lin-ep-01` (Ubuntu 24.04/26.04 LTS • Planned Host-Only IP: `192.168.56.30`)

This guide walks you through connecting a Linux endpoint to your **Wazuh 5.0 Manager** (`192.168.56.10`) over the encrypted **`1517/TCP`** HTTPS channel and enabling **`auditd`** telemetry for strong SOC detection coverage.

---

## 1. Prerequisites

1. **`wazuh-srv-01`** is running and healthy (see [02-wazuh-5.0-install.md](../installation/02-wazuh-5.0-install.md)).
2. Your Linux endpoint VM (`lin-ep-01`) has:
   - **Adapter 1:** NAT *(for downloading packages)*
   - **Adapter 2:** Host-Only Adapter *(static IP `192.168.56.30/24`)*
   - Minimum specs: `2 vCPU`, `2–4 GB RAM`, `25 GB` dynamic disk.
3. Verify `lin-ep-01` can reach the Wazuh Manager on port **`1517/TCP`**:

```bash
# Tests whether TCP port 1517 on 192.168.56.10 is open and reachable
nc -zv 192.168.56.10 1517
```

*(If `nc` is not installed, run `sudo apt install -y netcat-openbsd` or test with `timeout 3 bash -c "</dev/tcp/192.168.56.10/1517" && echo OPEN`.)*

---

## 2. Generate an Enrollment Token (Wazuh 5.0)

Unlike legacy Wazuh 4.x (which used port `1515/TCP`), Wazuh 5.0 enrolls agents securely using an **enrollment token** over port `1517/TCP`.

1. Open the Wazuh Dashboard (`https://192.168.56.10`).
2. Navigate to **Agents management** → **Enrollment tokens** *(or **Agents** → **Add agent** wizard)*.
3. Create a short-lived token for your lab endpoints.
4. Copy the token temporarily into your terminal — **NEVER save enrollment tokens inside Git files, screenshots, or Markdown docs!**

---

## 3. Add the Official Wazuh 5.x Repository (Ubuntu / Debian)

Run these commands inside `lin-ep-01`:

```bash
# Install prerequisite tools for verifying HTTPS APT repositories
sudo apt-get update
sudo apt-get install -y gnupg apt-transport-https curl

# Download and store Wazuh's official GPG signing key
curl -fsS https://packages.wazuh.com/key/GPG-KEY-WAZUH | \
  sudo gpg --no-default-keyring --keyring gnupg-ring:/usr/share/keyrings/wazuh.gpg --import
sudo chmod 644 /usr/share/keyrings/wazuh.gpg

# Register the official Wazuh 5.x APT repository
echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/5.x/apt/ stable main" | \
  sudo tee /etc/apt/sources.list.d/wazuh.list

# Refresh package lists so Ubuntu sees wazuh-agent
sudo apt-get update
```

**Beginner breakdown:**
- The **GPG key** proves that downloaded Wazuh packages genuinely come from Wazuh and haven't been tampered with.
- `packages.wazuh.com/5.x/apt/` ensures you install the **5.x agent** matching your Wazuh 5.0 manager.

---

## 4. Install and Enroll the Wazuh 5.0 Agent

> **Important `sudo` trap:** Environment variables (`WAZUH_MANAGER`, `WAZUH_ENROLLMENT_TOKEN`, etc.) **must be placed AFTER `sudo`**, otherwise `sudo` strips them for security!

Replace `<PASTE_YOUR_ENROLLMENT_TOKEN>` with the token you generated in Step 2:

```bash
sudo WAZUH_MANAGER='192.168.56.10' \
     WAZUH_ENROLLMENT_TOKEN='<PASTE_YOUR_ENROLLMENT_TOKEN>' \
     WAZUH_AGENT_NAME='lin-ep-01' \
     apt-get install -y wazuh-agent
```

*(Alternatively, copy the exact pre-filled deployment command generated inside **Wazuh Dashboard → Agents → Add agent**.)*

Now enable and start the service so it survives reboots:

```bash
sudo systemctl daemon-reexec
sudo systemctl enable --now wazuh-agent
```

---

## 5. Enable `auditd` for Process & Security Telemetry

Standard Linux logs (`auth.log`) show logins and `sudo`, while **`auditd`** captures deeper kernel-level events (like suspicious command executions, privilege escalation attempts, and edits to `/etc/passwd` or `/etc/shadow`).

```bash
# Install and enable the Linux Auditing Daemon
sudo apt-get install -y auditd audispd-plugins
sudo systemctl enable --now auditd

# Verify auditd is running
sudo systemctl status auditd --no-pager
```

Next, add the `<localfile>` block from [ossec-localfile-snippet.conf](../../configs/linux-agent/ossec-localfile-snippet.conf) inside `<ossec_config>` in **`/var/ossec/etc/ossec.conf`**:

```xml
  <!-- Linux Auditd logs -->
  <localfile>
    <log_format>audit</log_format>
    <location>/var/log/audit/audit.log</location>
  </localfile>
```

*(Check if `journald` or `/var/log/auth.log` is already included in your default `ossec.conf` to avoid duplicate events!)*

Restart the agent to apply your config edit:

```bash
sudo systemctl restart wazuh-agent
```

---

## 6. Verification Checklist

Run inside **`lin-ep-01`**:

```bash
# 1. Confirm service shows "active (running)"
sudo systemctl status wazuh-agent --no-pager

# 2. Check agent logs for successful enrollment and connection to 192.168.56.10:1517
sudo tail -n 30 /var/ossec/logs/ossec.log

# 3. Verify auditd is writing events
sudo ls -lh /var/log/audit/audit.log
```

**In Wazuh Dashboard (`https://192.168.56.10`):**
1. Go to **Agents management** → **Summary** (or **Endpoints**).
2. Confirm **`lin-ep-01`** appears with status **`Active`**.
3. Capture a genuine screenshot later for `screenshots/02-agents/`.

---

## 7. Quick Troubleshooting

| Issue | Check |
|---|---|
| `lin-ep-01` stays `Never connected` | Run `nc -zv 192.168.56.10 1517`; check UFW on `wazuh-srv-01` allows `1517/TCP`. |
| Enrollment rejected / token invalid | Generate a fresh enrollment token in the Dashboard; ensure vars were placed *after* `sudo`. |
| No `audit.log` events appearing | Confirm `sudo systemctl status auditd` is active and `<localfile>` is inside `<ossec_config>`. |
| Duplicate SSH alerts | Check whether both `journald` and `/var/log/auth.log` are enabled — keep only one source per event stream. |
