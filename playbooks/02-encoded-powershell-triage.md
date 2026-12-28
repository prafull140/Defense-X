# Playbook 02 — Encoded PowerShell Execution Triage (`T1059.001`, `T1027`)

- **Linked Rule:** [windows_encoded_powershell.yml](../rules/custom-rules/windows_encoded_powershell.yml)
- **MITRE ATT&CK:** Execution (`T1059.001`), Defense Evasion (`T1027`)
- **Data Source:** Sysmon Event ID `1` & Windows PowerShell Operational Event ID `4104` (`win-ep-01`)

---

## 1. Initial Alert Validation (L1)
Capture from the alert JSON / Discover view:
- **Endpoint (`agent.name`)**, **User (`user.name`)**, **Timestamp (UTC)**
- **Full Command Line (`process.command_line`)** — copy the Base64 string after `-enc` / `-EncodedCommand`
- **Parent Process (`process.parent.executable`)** — was it launched interactively (`explorer.exe`), or suspiciously by `winword.exe`, `cmd.exe`, `wscript.exe`, or a scheduled task?

## 2. Safely Decode Offline (NEVER Execute Unknown Payloads!)
Use the project's offline decoder in [toolkit/wazuh_investigator.py](../toolkit/wazuh_investigator.py):

```powershell
python toolkit\wazuh_investigator.py decode-ps "<BASE64_STRING_HERE>"
```

**Beginner safety note:** Decoding converts Base64 bytes back into readable text *without* running any commands. Never paste untrusted scripts into PowerShell to "see what happens".

## 3. Analyze the Decoded Content
Look for high-risk indicators:
- Download cradles (`IEX`, `Invoke-WebRequest`, `DownloadString`, `Net.WebClient`)
- Disabled defenses (`Set-MpPreference`, AMSI references, `-ExecutionPolicy Bypass`, `-WindowStyle Hidden`)
- Unexpected URLs, IPs, file paths, or scheduled-task persistence

## 4. Check Surrounding Endpoint Telemetry (±10 Minutes)
- Did PowerShell spawn child processes?
- Were new files written to `%TEMP%`, `%APPDATA%`, or `C:\ProgramData`?
- Were outbound network connections logged (Sysmon Event ID `3`) or DNS queries (`22`)?

## 5. Classification & Containment
- **Benign / Authorized Test:** Harmless `Write-Output` string from Phase 4 Test 4 or verified IT automation.
- **Suspicious / Malicious:** Isolate `win-ep-01` (VirtualBox → disconnect NAT adapter), capture memory/snapshot if investigating, kill malicious PID, inspect persistence (Run keys / Scheduled Tasks), and escalate using [soc-incident-report-template.md](../templates/incident-reports/soc-incident-report-template.md).
