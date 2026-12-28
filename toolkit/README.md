# Python Wazuh Alert Investigation Toolkit

> **Status:** `UNIT TESTED LOCALLY` *(Live Wazuh 5.0 API testing pending Phase 2 deployment)*  
> **Runtime:** Python 3.11+ (**zero third-party dependencies** — uses Python stdlib only!)

A beginner-friendly CLI helper built for SOC Analyst L1 triage workflows in [Enterprise-SOC-Home-Lab-Wazuh](../README.md).

---

## Features

1. **`analyze-file`** — Parses real exported Wazuh 5.0 (WCS / OpenSearch) or legacy 4.x `.json` / `.jsonl` alert files and generates a clean Markdown triage summary (severity counts, top rules, affected endpoints, MITRE ATT&CK techniques, top source IPs).
2. **`decode-ps`** — Safely decodes Base64 UTF-16LE strings captured in Windows PowerShell `-EncodedCommand` alerts **offline without executing anything**.
3. **`api-status`** — Tests authentication and connectivity against your local Wazuh 5.0 Manager REST API (`55000/TCP`) using credentials from your local `.env` file *(never hardcoded!)*.

---

## Beginner-Friendly Usage Examples

Run from the repository root in **PowerShell**:

```powershell
# 1. Show help for all commands
python toolkit\wazuh_investigator.py --help

# 2. Safely decode a Base64 PowerShell command offline (never runs it!)
python toolkit\wazuh_investigator.py decode-ps "VwByAGkAdABlAC0ATwB1AHQAcAB1AHQAIAAiAEgAZQBsAGwAbwAiAA=="

# 3. Summarize a REAL exported alert file from your Wazuh Dashboard
python toolkit\wazuh_investigator.py analyze-file logs\exported_alerts.jsonl --output testing\results\summary.md

# 4. Test live API connectivity (after copying .env.example -> .env with local lab credentials)
python toolkit\wazuh_investigator.py api-status --env-file .env
```

---

## Running Unit Tests

All tests use temporary in-memory/temp-dir **unit-test fixtures** (never presented as real lab alerts):

```powershell
python -m unittest discover -s toolkit\tests -v
```

---

## Security Notes

- **Never commit `.env`** — [.gitignore](../.gitignore) already blocks `.env` and `logs/*`.
- Set `WAZUH_VERIFY_SSL=false` **only** inside your isolated VirtualBox lab when using Wazuh's self-signed TLS certificate.
- Always treat decoded PowerShell scripts as potentially hostile text — read them, never execute them blindly.
