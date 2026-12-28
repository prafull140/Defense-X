# Troubleshooting Guide — Enterprise SOC Home Lab (Wazuh 5.0)

> **Scope:** Covers the most common VirtualBox 7.2, Windows 11 Home, Ubuntu 26.04 LTS, Wazuh 5.0.0, Agent, Rule, and Python Toolkit issues beginners encounter.

---

## 1. VirtualBox & Host OS Issues (Windows 11 Home)

| Symptom | Cause | Solution |
|---|---|---|
| `VBoxManage` is not recognized in PowerShell | VirtualBox folder is not on Windows `PATH` | Run with full path: `& "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" list vms` |
| CIM reports `VirtualizationFirmwareEnabled : False` | VBS / Memory Integrity enabled, or VT-x off in BIOS | Open **Task Manager → Performance → CPU** and check **Virtualization: Enabled**. If Disabled, enable Intel VT-x in BIOS/UEFI. |
| VM runs sluggishly with green turtle icon | Hyper-V / Memory Integrity coexistence | Close heavy host apps; or accept slightly slower `WHv` fallback if you prefer keeping Windows Memory Integrity ON. |
| Ubuntu Host-Only adapter has no IP | Host-Only DHCP is **Disabled** on your host | Assign static IP `192.168.56.10/24` manually (see [01-ubuntu-vm-setup.md](installation/01-ubuntu-vm-setup.md)). |

---

## 2. Wazuh 5.0 Server Issues (`wazuh-srv-01`)

### `wazuh-indexer` fails to start or crashes
- **Likely cause:** Not enough RAM (OpenSearch 3 needs ~4 GB heap on top of OS + Desktop).
- **Check:**
  ```bash
  free -h
  sudo journalctl -u wazuh-indexer -n 50 --no-pager
  ```
- **Fix:** Increase `wazuh-srv-01` RAM in VirtualBox to **8192–10240 MB**, or switch to a headless Ubuntu Server VM.

### Cannot open `https://192.168.56.10` in Windows browser
- **Check inside `wazuh-srv-01`:**
  ```bash
  ip -br addr                                   # Confirm 192.168.56.10 is assigned
  sudo ufw status verbose                       # Confirm 443/TCP is ALLOWED
  sudo systemctl status wazuh-dashboard --no-pager
  ```
- **Check on Windows PowerShell:**
  ```powershell
  Test-NetConnection -ComputerName 192.168.56.10 -Port 443
  ```

### Looking for `/var/ossec/etc/ossec.conf` on the **Manager**
- **Wazuh 5.0 change:** The Manager moved to:
  - Config: `/etc/wazuh-manager/wazuh-manager.conf`
  - Logs: `/var/wazuh-manager/logs/wazuh-manager.log` and `api.log`
  - API config: `/var/wazuh-manager/api/configuration/api.yaml`
  *(Note: **Agents** still use `ossec.conf`.)*

### Forgot generated `admin` password
- Use the official Wazuh 5.0 password tool on `wazuh-srv-01`:
  ```bash
  sudo /usr/share/wazuh-indexer/tools/wazuh-passwords-tool.sh --help
  ```
  Store the new password safely in a password manager or your gitignored `.env` file.

### `api-status` fails to reach port `55000`
- Confirm UFW allows `55000/TCP` from `192.168.56.0/24`.
- Confirm you passed `-ap 192.168.56.10` when running `wazuh-install-5.0.0.sh` (or inspect `host:` / `port:` in `/var/wazuh-manager/api/configuration/api.yaml` and restart `wazuh-manager`).

---

## 3. Agent Onboarding Issues (`lin-ep-01` & `win-ep-01`)

| Symptom | Cause | Fix |
|---|---|---|
| Agent stays `Never connected` | Port `1517/TCP` blocked or wrong Manager IP | Run `nc -zv 192.168.56.10 1517` (Linux) or `Test-NetConnection 192.168.56.10 -Port 1517` (Windows). Verify UFW allows `1517/TCP`. |
| Linux enrollment ignores token | Env vars placed **before** `sudo` | Always put vars **after** `sudo`: `sudo WAZUH_MANAGER='...' WAZUH_ENROLLMENT_TOKEN='...' apt-get install -y wazuh-agent`. |
| Enrollment token rejected | Token expired or copied with trailing whitespace | Generate a fresh token in Dashboard (`Agents management > Enrollment tokens`). |
| Windows `WazuhSvc` fails to start | Broken XML tag in `ossec.conf` | Inspect `C:\Program Files (x86)\ossec-agent\ossec.log` for syntax error line numbers. |
| Duplicate SSH alerts on Linux | Both `journald` and `/var/log/auth.log` configured | Keep only **one** of the two `<localfile>` blocks active, then `sudo systemctl restart wazuh-agent`. |
| No Sysmon events in Dashboard | Wrong channel name or Sysmon not installed | Run `Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational"` on `win-ep-01`. |

---

## 4. Detection Rules & Python Toolkit Issues

### Custom YAML rule fails to load or never triggers
1. Validate YAML indentation locally:
   ```powershell
   python -c "import glob, yaml; [yaml.safe_load(open(f, encoding='utf-8')) for f in glob.glob('rules/**/*.yml', recursive=True)]; print('OK')"
   ```
2. Trigger the test event once, open **Wazuh Dashboard → Discover**, inspect the raw JSON document, and confirm the exact WCS field names (e.g., `process.command_line` vs. `winlog.event_data.CommandLine`) match your rule.

### Python `api-status` prints SSL certificate error
- Wazuh uses a self-signed certificate inside the isolated lab. Set `WAZUH_VERIFY_SSL=false` inside your **local `.env` only** *(never in production!)*.

### Python `analyze-file` prints `Invalid JSON`
- Ensure the file exported from OpenSearch Dashboards / Wazuh is valid `.json` (array or OpenSearch `hits.hits` response) or `.jsonl` (one JSON object per line), saved as UTF-8.
