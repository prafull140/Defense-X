# Playbook 01 — Linux SSH Brute-Force Triage (`T1110.001`)

- **Linked Rule:** [linux_ssh_bruteforce.yml](../rules/custom-rules/linux_ssh_bruteforce.yml)
- **MITRE ATT&CK:** Credential Access — `T1110.001` (*Password Guessing*)
- **Data Source:** Linux `auth.log` / `journald` (`lin-ep-01`)

---

## 1. Initial Alert Validation (L1)
Collect these exact fields from the Wazuh Dashboard alert:
- **Timestamp (UTC)** — first failure and last failure
- **Target Endpoint (`agent.name`)** and IP
- **Source IP (`source.ip`)** — internal lab (`192.168.56.x`) or unexpected?
- **Targeted Username(s) (`user.name`)** — real account vs. random/fake user (`root`, `admin`, `fake_soc_test`)?
- **Attempt Count** — isolated typo (1–2) vs. repeated burst (≥5)?

## 2. Critical Escalation Check
> **Always ask:** *Did ANY login succeed from the same `source.ip` right after the failures?*

In Wazuh **Discover**, search within **±15 minutes** of the alert:
- Look for `Accepted password` or `Accepted publickey` from the same `source.ip`.
- Look for subsequent `sudo`, new user creation, or outbound downloads on `agent.name`.

## 3. Classification Decision
- **False Positive / Benign:** 1–2 typos from a known admin IP, or planned Phase 4 test from `kali  linux` (`192.168.56.40`).
- **True Positive (Unsuccessful Attempt):** Repeated failures from an unauthorized source, **zero** successful logins.
- **True Positive (CRITICAL — Suspected Compromise):** Failed burst **followed by** a successful login! Escalate immediately.

## 4. Containment & Remediation Steps
*(Execute only inside authorized lab / approved systems)*
1. If compromised: isolate the VM networking in VirtualBox (disconnect Adapter 1 NAT / keep Host-Only for evidence review) and snapshot the VM state before wiping.
2. Block the offending IP via UFW: `sudo ufw deny from <SRC_IP> to any port 22 proto tcp`.
3. Enforce SSH best practices: disable password auth (use SSH keys), disable root SSH login (`PermitRootLogin no`), and consider `fail2ban`.
4. Rotate credentials for any targeted/compromised account.

## 5. Evidence & Reporting
- Save raw matching alerts via [alert-triage-ticket-template.md](../templates/incident-reports/alert-triage-ticket-template.md).
- If escalated, complete [soc-incident-report-template.md](../templates/incident-reports/soc-incident-report-template.md).
