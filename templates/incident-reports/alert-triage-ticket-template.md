# L1 Alert Triage Ticket — [TICKET-001]

> **Template Notice:** Quick reusable triage note for individual Wazuh alerts. Fill in only real observations.

| Field | Entry |
|---|---|
| **Ticket ID** | `[TICKET-001]` |
| **Alert Timestamp (UTC)** | `[YYYY-MM-DD HH:MM:SS UTC]` |
| **Wazuh Rule / `sigma_id`** | `[Rule Title / UUID]` |
| **Endpoint (`agent.name`)** | `[e.g., lin-ep-01]` |
| **Severity** | `[Low / Medium / High / Critical]` |
| **MITRE Tag(s)** | `[e.g., attack.t1110.001]` |
| **Playbook Followed** | `[e.g., playbooks/01-ssh-bruteforce-triage.md]` |

### Triage Findings
- **Who / What:** `[Actor user, process, or source IP]`
- **Correlated Activity (±10 min):** `[Any related logins, child processes, or file changes?]`
- **Classification:** `[ ] False Positive  [ ] Benign Authorized Test  [ ] True Positive (Escalate L2)`
- **Justification:** `[1–2 factual sentences explaining your verdict]`

### Disposition
- **Action Taken:** `[Closed / Tuned / Escalated to INC-YYYY-MM-DD-001]`
- **Analyst / Date:** `[Your Name — YYYY-MM-DD]`
