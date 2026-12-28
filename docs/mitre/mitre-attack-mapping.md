# MITRE ATT&CK Mapping & Detection Coverage

> **Status:** `DESIGNED / PENDING LIVE VALIDATION`  
> **Reference Framework:** [MITRE ATT&CK Enterprise Matrix](https://attack.mitre.org/)

This document maps every custom detection rule in this project to its corresponding **MITRE ATT&CK tactic, technique, log source, and validation status**. Untested rules are explicitly marked **Pending** — no coverage claims are fabricated.

---

## 1. Custom Detection Coverage Matrix

| Rule ID (Sigma UUID) | Rule Name | Tactic(s) | Technique ID(s) | Platform | Primary Telemetry | Severity | Status |
|---|---|---|---|---|---|---|---|
| `e591cf65-...-505af465efc4` | [Repeated Failed SSH Login Attempts](../../rules/custom-rules/linux_ssh_bruteforce.yml) | Credential Access | [T1110.001](https://attack.mitre.org/techniques/T1110/001/) *(Password Guessing)* | Linux | `auth.log` / `journald` | Medium | ⏳ Pending |
| `696d40cb-...-b48fedb451b3` | [Suspicious Interactive Root Shell / Sudo](../../rules/custom-rules/linux_suspicious_sudo_shell.yml) | Privilege Escalation, Defense Evasion | [T1548.003](https://attack.mitre.org/techniques/T1548/003/) *(Sudo and Sudo Caching)* | Linux | `auditd` / `auth.log` | High | ⏳ Pending |
| `6f26c8c4-...-8d0d2998967a` | [Encoded PowerShell Execution](../../rules/custom-rules/windows_encoded_powershell.yml) | Execution, Defense Evasion | [T1059.001](https://attack.mitre.org/techniques/T1059/001/) *(PowerShell)*, [T1027](https://attack.mitre.org/techniques/T1027/) *(Obfuscation)* | Windows | Sysmon ID `1` / PowerShell `4104` | High | ⏳ Pending |
| `cf5412e2-...-bfad034bd8de` | [Local Account Added to Administrators](../../rules/custom-rules/windows_local_admin_creation.yml) | Persistence, Privilege Escalation | [T1098](https://attack.mitre.org/techniques/T1098/) *(Account Manipulation)*, [T1136.001](https://attack.mitre.org/techniques/T1136/001/) *(Local Account)* | Windows | Windows Security `4732` / Sysmon ID `1` | High | ⏳ Pending |
| `8b26204d-...-1e9d5071756a` | [SOC Lab FIM Canary Modification](../../rules/custom-rules/cross_platform_fim_canary.yml) | Impact | [T1565.001](https://attack.mitre.org/techniques/T1565/001/) *(Stored Data Manipulation)* | Linux & Windows | Wazuh FIM (`syscheck`) | Medium | ⏳ Pending |

---

## 2. Coverage by MITRE ATT&CK Tactic

```mermaid
flowchart LR
    EX["Execution<br/>T1059.001 (1 rule)"] --> PE["Persistence<br/>T1098, T1136.001 (1 rule)"]
    PE --> PR["Privilege Escalation<br/>T1548.003, T1098 (2 rules)"]
    PR --> DE["Defense Evasion<br/>T1027, T1548.003 (2 rules)"]
    DE --> CA["Credential Access<br/>T1110.001 (1 rule)"]
    CA --> IM["Impact<br/>T1565.001 (1 rule)"]
```

*(Tactics shown reflect planned custom rule coverage only — built-in Wazuh 5.0 Sigma rule packs add much broader baseline coverage once deployed.)*

---

## 3. Known Detection Gaps & Future Portfolio Enhancements

Being honest about detection gaps demonstrates real SOC engineering maturity:

| Gap | Why It Matters | Planned Improvement |
|---|---|---|
| **No DNS / Network C2 Telemetry Yet** | Encoded PowerShell is often followed by outbound beaconing (`T1071.001`) | Add Suricata or Zeek sensor VM or Sysmon Event ID `3` / `22` rules |
| **No Correlation Thresholds in Raw YAML** | Single failed SSH login is noisy; true brute force means ≥5 failures in 60s | Tune aggregation/threshold conditions inside Wazuh 5.0 Security Analytics monitors |
| **No Cloud / Identity Telemetry** | Enterprise SOCs also monitor Entra ID / AWS CloudTrail | Add optional mock JSON CloudTrail ingestion via custom WCS decoder |
| **No Active Response Enabled** | Lab focuses on *detection + triage* first before automated blocking | Document safe Active Response experiment after Phase 6 review |
