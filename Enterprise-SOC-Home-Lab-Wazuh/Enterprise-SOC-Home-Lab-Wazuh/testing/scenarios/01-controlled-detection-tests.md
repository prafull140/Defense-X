# Controlled Detection Testing Procedures

> **Status:** `READY TO EXECUTE` *(No live tests run yet — zero fabricated alerts or results!)*  
> **Safety Scope:** Run **ONLY** inside your isolated VirtualBox Host-Only home lab (`192.168.56.0/24`). Never run simulated attacks against networks or computers you do not own.

This guide gives you **safe, reversible, beginner-friendly tests** to verify each custom detection rule in [rules/custom-rules/](../../rules/custom-rules/).

---

## Pre-Test Safety Checklist

- [ ] `wazuh-srv-01` (`192.168.56.10`) is healthy and Dashboard loads.
- [ ] Target endpoint VMs (`lin-ep-01`, `win-ep-01`) show **`Active`** in Wazuh Dashboard.
- [ ] Snapshot taken on endpoint VMs before testing (so rollback takes seconds!).
- [ ] Do **NOT** run Windows PowerShell / admin tests on your daily-driver host laptop — use `win-ep-01` VM only.

---

## Test 1 — FIM Canary File Tampering (`T1565.001`) *(Safest First Test!)*

- **Rule:** [cross_platform_fim_canary.yml](../../rules/custom-rules/cross_platform_fim_canary.yml)
- **Target:** `lin-ep-01` (or `win-ep-01`)

### Linux Commands (`lin-ep-01`)
```bash
# 1. Create the watched folder (if not already present) and drop a harmless canary file
sudo mkdir -p /opt/soc-lab-watch
echo "soc-lab-fim-baseline" | sudo tee /opt/soc-lab-watch/canary.txt

# 2. Modify the file to trigger a real-time FIM event
echo "soc-lab-fim-modified $(date -u)" | sudo tee -a /opt/soc-lab-watch/canary.txt
```

### Windows Commands (`win-ep-01` VM — Admin PowerShell)
```powershell
New-Item -ItemType Directory -Path "C:\SOC-Lab-Watch" -Force | Out-Null
"soc-lab-fim-baseline" | Out-File "C:\SOC-Lab-Watch\canary.txt"
"soc-lab-fim-modified" | Out-File "C:\SOC-Lab-Watch\canary.txt" -Append
```

- **What to Verify in Wazuh Dashboard:** Filter **Discover / Findings** for `file.path` containing `canary.txt` and `event.action` (`added` / `modified`).
- **Cleanup:** `sudo rm -f /opt/soc-lab-watch/canary.txt` *(Linux)* or `Remove-Item "C:\SOC-Lab-Watch\canary.txt" -ErrorAction SilentlyContinue` *(Windows)*.

---

## Test 2 — Repeated Failed SSH Logins (`T1110.001`)

- **Rule:** [linux_ssh_bruteforce.yml](../../rules/custom-rules/linux_ssh_bruteforce.yml)
- **Target:** `lin-ep-01` (`192.168.56.30`) — triggered from `kali  linux` (`192.168.56.40`) or your Windows host over Host-Only network.

### Safe Execution (5 intentional bad-password attempts for a non-existent user)
```bash
# Run 5 harmless failed login attempts with a fake username (never targets real accounts)
for i in 1 2 3 4 5; do
  ssh -o BatchMode=no -o NumberOfPasswordPrompts=1 -o StrictHostKeyChecking=no fake_soc_test@192.168.56.30
done
```
*(Press Enter when prompted for a password to fail cleanly each time.)*

- **What to Verify:** Look for `Failed password` / `Invalid user fake_soc_test` in **Discover** and verify the custom rule fires with `attack.t1110.001`.
- **Cleanup:** None required (failed logins leave no files or persistence). Wait 2 minutes and verify no real user was locked out.

---

## Test 3 — Interactive Root Shell / Sensitive File Read via Sudo (`T1548.003`)

- **Rule:** [linux_suspicious_sudo_shell.yml](../../rules/custom-rules/linux_suspicious_sudo_shell.yml)
- **Target:** `lin-ep-01`

### Safe Execution
```bash
# Benign read-only sudo test (prints only the first line structure — never screenshot /etc/shadow hashes!)
sudo ls -l /etc/shadow

# Benign shell spawn test and immediate exit
sudo /bin/sh -c "echo soc-lab-sudo-test"
```

> **Privacy Reminder:** Never display or screenshot actual password hashes from `/etc/shadow`!

- **What to Verify:** Look for `process.executable: /usr/bin/sudo` and `process.command_line` matching `/etc/shadow` or `/bin/sh`.
- **Cleanup:** None needed (purely read-only echo commands).

---

## Test 4 — Encoded PowerShell Execution (`T1059.001`, `T1027`)

- **Rule:** [windows_encoded_powershell.yml](../../rules/custom-rules/windows_encoded_powershell.yml)
- **Target:** `win-ep-01` **VM only**

### Safe Execution (Benign `Write-Output` Encoded in Base64)
```powershell
# Encode a completely harmless message ("SOC Lab Detection Test") into UTF-16LE Base64
$cmd = 'Write-Output "SOC Lab Encoded PS Test"'
$encoded = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($cmd))

# Run PowerShell with -EncodedCommand so Sysmon & PowerShell logs capture it
powershell.exe -NoProfile -EncodedCommand $encoded
```

- **What to Verify:** Inspect Sysmon Event ID `1` (Process Create) / PowerShell Operational Event ID `4104` in **Discover** showing `-EncodedCommand`.
- **Cleanup:** None required (only prints a text message and exits).

---

## Test 5 — Temporary Local User Added to Administrators (`T1098`, `T1136.001`)

- **Rule:** [windows_local_admin_creation.yml](../../rules/custom-rules/windows_local_admin_creation.yml)
- **Target:** `win-ep-01` **VM only** (Administrator PowerShell)

### Safe Execution (Create, Verify, Immediately Delete!)
```powershell
# Generate a random strong temporary password (never hardcoded or saved)
$pw = ConvertTo-SecureString ([guid]::NewGuid().ToString() + "!Aa1") -AsPlainText -Force

# Create a temporary test user and add to local Administrators
New-LocalUser -Name "soclab_temp" -Password $pw -Description "SOC Lab Detection Test - Remove Immediately"
Add-LocalGroupMember -Group "Administrators" -Member "soclab_temp"
```

- **What to Verify:** Windows Security Event ID `4732` (member added to local security-enabled group `Administrators`).
- **Mandatory Immediate Cleanup:**
```powershell
Remove-LocalGroupMember -Group "Administrators" -Member "soclab_temp"
Remove-LocalUser -Name "soclab_temp"
Get-LocalUser -Name "soclab_temp" -ErrorAction SilentlyContinue  # Expect no output
```

---

## Live Validation Results Log (Fill In ONLY After Real Testing)

| Test # | Rule File | Date Executed (UTC) | Endpoint | Alert Fired? | Screenshot Saved? | Tuning Notes |
|---|---|---|---|---|---|---|
| 1 | `cross_platform_fim_canary.yml` | *Pending* | `lin-ep-01` / `win-ep-01` | ⏳ Pending | ⏳ Pending | — |
| 2 | `linux_ssh_bruteforce.yml` | *Pending* | `lin-ep-01` | ⏳ Pending | ⏳ Pending | — |
| 3 | `linux_suspicious_sudo_shell.yml` | *Pending* | `lin-ep-01` | ⏳ Pending | ⏳ Pending | — |
| 4 | `windows_encoded_powershell.yml` | *Pending* | `win-ep-01` | ⏳ Pending | ⏳ Pending | — |
| 5 | `windows_local_admin_creation.yml` | *Pending* | `win-ep-01` | ⏳ Pending | ⏳ Pending | — |
