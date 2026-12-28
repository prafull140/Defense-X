# Genuine Screenshot Collection Guide

> **Integrity Rule:** Every screenshot added to this repository **MUST** be captured directly from your own live VirtualBox lab (`wazuh-srv-01`, `lin-ep-01`, `win-ep-01`). **Never** use stock images, AI-generated dashboards, or edited/fabricated alerts!

---

## 1. Before You Capture — Privacy & Secrets Redaction Checklist

Check every screenshot **before** saving it into `screenshots/`:
- [ ] **No passwords** (blur or crop terminal output from `wazuh-install-5.0.0.sh`!)
- [ ] **No enrollment tokens** (`WAZUH_ENROLLMENT_TOKEN` values)
- [ ] **No public IPs, home Wi-Fi names, or router MAC addresses** (private lab `192.168.56.x` is safe)
- [ ] **No personal Windows account emails, full desktop taskbar notifications, or unrelated browser tabs**
- [ ] **No `/etc/shadow` hashes or raw private keys**

**Tip on Windows 11:** Press `Win + Shift + S` (Snipping Tool) to capture just the browser tab or terminal window instead of your entire screen.

---

## 2. Exact Screenshot Checklist (Save in PNG Format)

### Folder 1: `screenshots/01-installation/`
| Suggested Filename | What to Capture |
|---|---|
| `01-wazuh-services-active.png` | Terminal inside `wazuh-srv-01` showing `wazuh-indexer`, `wazuh-manager`, and `wazuh-dashboard` all `active (running)` |
| `02-wazuh-listening-ports.png` | Output of `sudo ss -tulnp` showing ports `443`, `1517`, `55000`, and `9200` |
| `03-wazuh-dashboard-login.png` | Clean browser view of `https://192.168.56.10` login screen |
| `04-wazuh-dashboard-overview.png` | Wazuh 5.0 Overview page immediately after login |

### Folder 2: `screenshots/02-agents/`
| Suggested Filename | What to Capture |
|---|---|
| `01-linux-agent-active.png` | `sudo systemctl status wazuh-agent auditd` on `lin-ep-01` |
| `02-windows-agent-sysmon.png` | `Get-Service -Name WazuhSvc, Sysmon64` showing `Running` on `win-ep-01` |
| `03-dashboard-agents-summary.png` | Wazuh Dashboard **Agents management** showing both `lin-ep-01` and `win-ep-01` as **Active** |

### Folder 3: `screenshots/03-detections/`
| Suggested Filename | What to Capture |
|---|---|
| `01-fim-canary-alert.png` | Real Dashboard alert/event from Test 1 (`canary.txt` added/modified) |
| `02-ssh-bruteforce-alert.png` | Real failed SSH login burst from Test 2 (`T1110.001`) |
| `03-sudo-abuse-alert.png` | Real sudo command event from Test 3 (`T1548.003`) |
| `04-encoded-powershell-alert.png` | Real Sysmon/PowerShell encoded command event from Test 4 (`T1059.001`, `T1027`) |
| `05-local-admin-4732-alert.png` | Real Event ID `4732` / `soclab_temp` alert from Test 5 (`T1098`, `T1136.001`) |

### Folder 4: `screenshots/04-investigations/`
| Suggested Filename | What to Capture |
|---|---|
| `01-toolkit-decode-ps.png` | PowerShell output running `python toolkit\wazuh_investigator.py decode-ps` on the real captured Base64 string |
| `02-toolkit-analyze-summary.png` | Terminal output running `analyze-file` on your real exported `.json`/`.jsonl` alerts |
| `03-mitre-dashboard-view.png` | Wazuh Dashboard MITRE ATT&CK view populated by real test detections |

---

## 3. How to Add Screenshots to `README.md` (After Capturing)

Once real `.png` files are saved, embed them using relative Markdown links:

```markdown
### Live Lab Evidence
![Wazuh Dashboard Agents Active](screenshots/02-agents/03-dashboard-agents-summary.png)
![Encoded PowerShell Detection](screenshots/03-detections/04-encoded-powershell-alert.png)
```

> **Current Status:** All 4 `screenshots/` subfolders are intentionally empty (tracked with `.gitkeep`) until real live lab screenshots are captured.
