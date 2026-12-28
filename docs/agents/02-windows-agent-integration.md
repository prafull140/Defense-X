# Windows Endpoint Agent Integration Guide (Wazuh 5.0 + Sysmon)

> **Status:** `DOCS READY` *(Live agent enrollment pending Phase 2 server deployment)*  
> **Official Reference:** [Wazuh 5.0 Agent Installation (Windows)](https://documentation.wazuh.com/current/installation-guide/wazuh-agent/index.html)  
> **Target Endpoint:** `win-ep-01` (Windows 10/11 Evaluation VM • Planned Host-Only IP: `192.168.56.20`)

> **Safety Recommendation:** Install the test endpoint agent inside an **isolated Windows VM** (`win-ep-01`) rather than on your daily-driver Windows 11 host PC — especially before running Phase 4 detection testing scenarios!

---

## 1. Prerequisites

1. **`wazuh-srv-01`** is running at `192.168.56.10`.
2. `win-ep-01` is configured with:
   - **Adapter 1:** NAT *(for updates/downloads)*
   - **Adapter 2:** Host-Only Adapter *(static IP `192.168.56.20/24`)*
   - Recommended specs: `4 vCPU`, `4 GB RAM`, `60 GB` dynamic disk.
3. Verify connectivity to port **`1517/TCP`** from **Administrator PowerShell**:

```powershell
# Confirm TCP port 1517 on the Wazuh Manager is reachable
Test-NetConnection -ComputerName 192.168.56.10 -Port 1517
```

**Expected result:** `TcpTestSucceeded : True`.

---

## 2. Generate an Enrollment Token

1. Open the Wazuh Dashboard (`https://192.168.56.10`).
2. Go to **Agents management** → **Enrollment tokens** *(or **Agents** → **Add agent** → **Windows**)*.
3. Copy the newly generated enrollment token temporarily. **Never commit tokens to Git!**

---

## 3. Download & Install the Wazuh 5.0.0 Windows Agent (`.msi`)

You can download `wazuh-agent-5.0.0.msi` directly from the official Wazuh packages URL provided inside the **Wazuh Dashboard → Add agent** wizard (or via [Wazuh's official Windows agent docs](https://documentation.wazuh.com/current/installation-guide/wazuh-agent/wazuh-agent-package-windows.html)).

Once `wazuh-agent-5.0.0.msi` is in your current PowerShell directory, run **as Administrator**:

### PowerShell (Silent Install + Auto-Enroll)
```powershell
Start-Process -FilePath ".\wazuh-agent-5.0.0.msi" `
  -ArgumentList '/q WAZUH_MANAGER="192.168.56.10" WAZUH_ENROLLMENT_TOKEN="<PASTE_YOUR_ENROLLMENT_TOKEN>" WAZUH_AGENT_NAME="win-ep-01"' `
  -Wait
```

### Command Prompt (Alternative)
```cmd
start /wait wazuh-agent-5.0.0.msi /q WAZUH_MANAGER="192.168.56.10" WAZUH_ENROLLMENT_TOKEN="<PASTE_YOUR_ENROLLMENT_TOKEN>" WAZUH_AGENT_NAME="win-ep-01"
```

**Start the Windows Service** (Service Name: `WazuhSvc`, Display Name: `Wazuh`):

```powershell
Start-Service -Name WazuhSvc
Get-Service -Name WazuhSvc
```

**Beginner breakdown:**
- `/q` runs the installer silently without pop-up dialogs.
- `WAZUH_ENROLLMENT_TOKEN` authenticates your endpoint safely during enrollment over `1517/TCP`.
- `WAZUH_AGENT_NAME` gives the endpoint a clean name (`win-ep-01`) inside the Dashboard instead of a random Windows desktop hostname.

---

## 4. Install Sysmon for Deep Windows Visibility

Default Windows Security logs miss valuable process details (such as full command-line arguments, parent/child process trees, and network connections per process). **Microsoft Sysmon (Sysinternals)** fills that gap!

1. Download **Sysmon** from Microsoft's official Sysinternals site:  
   `https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon`
2. Extract `Sysmon64.exe` into `C:\Tools\Sysmon\`.
3. Download a well-maintained, modular community Sysmon configuration XML (for example, review [SwiftOnSecurity/sysmon-config](https://github.com/SwiftOnSecurity/sysmon-config) before installing).
4. Install Sysmon from **Administrator PowerShell**:

```powershell
cd C:\Tools\Sysmon
.\Sysmon64.exe -accepteula -i sysmonconfig-export.xml
```

5. Verify the Sysmon service and Event Channel are active:

```powershell
Get-Service -Name Sysmon64
Get-WinEvent -ListLog "Microsoft-Windows-Sysmon/Operational" | Select-Object LogName, IsEnabled, RecordCount
```

---

## 5. Forward Sysmon & PowerShell Logs to Wazuh

Open Notepad **as Administrator** and edit:
`C:\Program Files (x86)\ossec-agent\ossec.conf`

Add the `<localfile>` blocks from [ossec-localfile-snippet.conf](../../configs/windows-agent/ossec-localfile-snippet.conf) inside the `<ossec_config>` section:

```xml
  <!-- Sysmon Operational Event Channel -->
  <localfile>
    <location>Microsoft-Windows-Sysmon/Operational</location>
    <log_format>eventchannel</log_format>
  </localfile>

  <!-- PowerShell Script Block & Execution Visibility -->
  <localfile>
    <location>Microsoft-Windows-PowerShell/Operational</location>
    <log_format>eventchannel</log_format>
  </localfile>
```

> **Tip:** Enable **PowerShell Script Block Logging** inside `win-ep-01` via **Local Group Policy (`gpedit.msc`)** → *Administrative Templates → Windows Components → Windows PowerShell → Turn on PowerShell Script Block Logging* so suspicious encoded commands are logged in full!

Restart the Wazuh Agent service to apply changes:

```powershell
Restart-Service -Name WazuhSvc
```

---

## 6. Verification Checklist

Run in **Administrator PowerShell** on `win-ep-01`:

```powershell
# 1. Confirm WazuhSvc and Sysmon64 are both Running
Get-Service -Name WazuhSvc, Sysmon64

# 2. Check the last 25 lines of the Wazuh Windows agent log
Get-Content "C:\Program Files (x86)\ossec-agent\ossec.log" -Tail 25

# 3. Confirm Sysmon is actively recording events
Get-WinEvent -LogName "Microsoft-Windows-Sysmon/Operational" -MaxEvents 5 | Select-Object TimeCreated, Id, LevelDisplayName
```

**In Wazuh Dashboard (`https://192.168.56.10`):**
1. Open **Agents management** → confirm **`win-ep-01`** shows **`Active`**.
2. Open **Threat hunting / Discover** → filter by `agent.name: win-ep-01` to confirm real telemetry arrives.
3. Capture genuine screenshots later for `screenshots/02-agents/`.

---

## 7. Quick Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `Test-NetConnection -Port 1517` fails | Wrong static IP or UFW blocking `1517/TCP` | Check `ipconfig` on Windows and `sudo ufw status` on `wazuh-srv-01` |
| `WazuhSvc` stops immediately | XML syntax typo in `ossec.conf` | Inspect `ossec.log` for line number & validate closing `</localfile>` tags |
| Agent shows `Active` but no Sysmon events | Sysmon not installed or wrong channel name | Check `Get-WinEvent -ListLog "*Sysmon*"` matches `Microsoft-Windows-Sysmon/Operational` |
| PowerShell events missing | Script Block Logging disabled | Enable via `gpedit.msc` (Windows Pro/Enterprise) or local registry policy |
