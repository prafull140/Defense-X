# Playbook 03 — Privilege Escalation & Local Admin Group Changes

- **Linked Rules:**
  - [linux_suspicious_sudo_shell.yml](../rules/custom-rules/linux_suspicious_sudo_shell.yml) (`T1548.003`)
  - [windows_local_admin_creation.yml](../rules/custom-rules/windows_local_admin_creation.yml) (`T1098`, `T1136.001`)
- **Data Sources:** Linux `auditd` / `auth.log` • Windows Security Event ID `4732` / Sysmon ID `1`

---

## 1. Initial Alert Validation (L1)
Record:
- **Endpoint (`agent.name`)** & **Timestamp (UTC)**
- **Actor User** (who ran `sudo` or added the Windows account?)
- **Target Account / Group** (e.g., `soclab_temp` added to `Administrators`, or `sudo /bin/sh`)
- **Command Line / Process Tree** (was this expected maintenance or an unexpected shell spawned by a web/app service?)

## 2. Verification Questions
1. Was there a **change ticket / approved lab test** matching this exact user and timestamp?
2. On **Linux**: Were `/etc/sudoers`, `/etc/passwd`, `/etc/shadow`, or `~/.ssh/authorized_keys` modified right after?
3. On **Windows**: Was Event ID `4720` (*User account created*) logged shortly before Event ID `4732` (*Member added to local group*)?
4. Did the newly privileged account log in remotely (RDP/SSH) shortly afterward?

## 3. Containment & Remediation
- **Linux:** Lock unauthorized accounts (`sudo usermod -L <user>`), revert unauthorized `sudoers` edits using `sudo visudo`, and inspect active sessions (`who`, `ps auxf`).
- **Windows:** Remove unauthorized accounts from `Administrators`:
  ```powershell
  Remove-LocalGroupMember -Group "Administrators" -Member "<UNAUTHORIZED_USER>"
  Disable-LocalUser -Name "<UNAUTHORIZED_USER>"
  ```
- **Both:** Rotate credentials of affected admin accounts and preserve evidence logs before deleting test/attacker artifacts.

## 4. Reporting
Document verdict (`Benign Test` / `False Positive` / `True Positive Escalated`) using [alert-triage-ticket-template.md](../templates/incident-reports/alert-triage-ticket-template.md) or [soc-incident-report-template.md](../templates/incident-reports/soc-incident-report-template.md).
