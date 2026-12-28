# Playbook 04 — File Integrity Monitoring (FIM) Tampering Triage

- **Linked Rule:** [cross_platform_fim_canary.yml](../rules/custom-rules/cross_platform_fim_canary.yml)
- **MITRE ATT&CK:** Impact — `T1565.001` (*Stored Data Manipulation*)
- **Data Source:** Wazuh FIM (`syscheck` — Linux `/opt/soc-lab-watch` & Windows `C:\SOC-Lab-Watch`)

---

## 1. Initial Alert Validation (L1)
Capture:
- **Endpoint (`agent.name`)**, **File Path (`file.path`)**, **Event Action** (`added`, `modified`, `deleted`)
- **Hash Changes** (`before` vs. `after` SHA256 if available in event JSON)
- **User / Process Responsible** (correlate with `auditd` on Linux or Sysmon ID `1`/`11` on Windows)
- **Timestamp (UTC)**

## 2. Determine Legitimacy
- Does the change align with an OS patch, approved software update, or Phase 4 Test 1 canary test?
- Is the file executable, script, config (`/etc/ssh/sshd_config`, `hosts`), or a canary file?
- Check if multiple files changed in rapid succession (potential wiper/ransomware pattern!).

## 3. Containment & Recovery
1. If unauthorized: preserve a copy/hash of the altered file as evidence (**do not delete evidence first** in real incidents).
2. Restore the file from a known-good backup or VirtualBox snapshot.
3. Review permissions (`ls -la` on Linux / `icacls` on Windows) so non-admin users cannot alter sensitive directories.
4. Check for persistence or lateral movement originating from the same user/process.

## 4. Reporting & Tuning
- For expected updates causing alert fatigue, narrow `<syscheck>` exclusions carefully (*never* blindly exclude system binary folders!).
- Document findings in [alert-triage-ticket-template.md](../templates/incident-reports/alert-triage-ticket-template.md).
