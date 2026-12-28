<div align="center">

![Enterprise SOC Home Lab — Wazuh SIEM Banner](assets/banner.jpg)

# Enterprise SOC Home Lab — Wazuh SIEM

**A beginner-friendly, portfolio-ready SOC Analyst L1 detection, triage, and incident response home lab built on Wazuh 5.0.**

![Status](https://img.shields.io/badge/Project%20Status-Foundation%20Complete%20(15%2F15)-10B981?style=for-the-badge)
![SIEM](https://img.shields.io/badge/Target%20SIEM-Wazuh%205.0.0-22D3EE?style=for-the-badge)
![Platform](https://img.shields.io/badge/Hypervisor-VirtualBox%207.2-1E293B?style=for-the-badge)
![Framework](https://img.shields.io/badge/Framework-MITRE%20ATT%26CK-F59E0B?style=for-the-badge)
![Lab](https://img.shields.io/badge/Deployment-Pending%20Verification-FBBF24?style=for-the-badge)

[Architecture](#-architecture-overview) • [Roadmap](#-phased-roadmap) • [Deliverables](#-deliverables--status) • [Project Structure](#-repository-structure) • [Environment](#-local-environment-summary) • [Disclaimer](#-ethics--integrity-statement)

</div>

---

## 🎯 Project Objective

This repository documents the end-to-end design, deployment, detection engineering, testing, and triage workflows of a local **Enterprise SOC Home Lab** powered by **Wazuh SIEM / XDR**.

It is built specifically as a **SOC Analyst L1 portfolio project** with three core goals:
1. **Hands-on Realism:** Deploy a real Wazuh 5.0 all-in-one server and connect real Linux and Windows endpoints inside an isolated VirtualBox lab network.
2. **Beginner-Friendly Clarity:** Explain every installation step, configuration change, detection rule, and investigation command in plain language.
3. **Strict Honesty:** No fabricated alerts, fake screenshots, or invented investigation outcomes. Every untested feature is explicitly marked **Planned / Pending** until verified on the live lab.

> **Reference Inspiration:** Inspired by the structure and operational goals of [THeOLdMAn48/Enterprise-SOC-Detection-and-Response-Wazuh](https://github.com/THeOLdMAn48/Enterprise-SOC-Detection-and-Response-Wazuh), redesigned from scratch around **official Wazuh 5.0 documentation** and the local hardware environment.

---

## 🏗️ Architecture Overview

![Planned Wazuh 5.0 SOC Architecture Diagram](assets/architecture-diagram.svg)

Wazuh 5.0 processes endpoint telemetry using a streamlined four-stage pipeline:

`Collect (Wazuh Agent)` → `Normalize (Wazuh Manager)` → `Store (Wazuh Indexer)` → `Detect (Security Analytics)`

- **Encrypted Agent Transport:** Wazuh 5.x agents communicate with the Manager over a single HTTPS channel (`1517/TCP`).
- **Direct Indexing:** The Wazuh Manager writes normalized Wazuh Common Schema (WCS) events straight to the OpenSearch 3-based Wazuh Indexer over TLS (Filebeat is no longer used in 5.0).
- **Sigma-Compatible Detections:** Detection rules run inside the Indexer via Security Analytics using YAML rules aligned to MITRE ATT&CK.

📄 For the full Mermaid diagram, port matrix, Wazuh 5.0 vs. 4.x differences, and beginner glossary, read [docs/architecture.md](docs/architecture.md).

---

## 📋 Deliverables & Status

| # | Deliverable | Location | Status |
|---|---|---|---|
| 1 | Complete project folder structure | Repository root | ✅ **Complete (Phase 1)** |
| 2 | Professional `README.md` | [README.md](README.md) | ✅ **Complete (Phase 1)** |
| 3 | Original cybersecurity project banner | [assets/banner.jpg](assets/banner.jpg) | ✅ **Complete (Phase 1)** |
| 4 | Accurate SOC architecture diagram | [assets/architecture-diagram.svg](assets/architecture-diagram.svg) & [docs/architecture.md](docs/architecture.md) | ✅ **Complete (Phase 1)** |
| 5 | Ubuntu & Wazuh installation documentation | [docs/installation/](docs/installation/) | ✅ **Docs Ready** *(Live install pending)* |
| 6 | Windows & Linux agent integration guides | [docs/agents/](docs/agents/) | ✅ **Docs Ready** *(Enrollment pending)* |
| 7 | Original Wazuh custom detection rules | [rules/](rules/) | ✅ **5 Rules + 1 Decoder** *(Live test pending)* |
| 8 | Controlled detection testing procedures | [testing/scenarios/](testing/scenarios/) | ✅ **Docs Ready** *(Live test pending)* |
| 9 | MITRE ATT&CK mapping documentation | [docs/mitre/mitre-attack-mapping.md](docs/mitre/mitre-attack-mapping.md) | ✅ **Complete** *(Coverage pending validation)* |
| 10 | SOC alert triage & incident response playbooks | [playbooks/](playbooks/) | ✅ **Complete (4 playbooks)** |
| 11 | Python-based Wazuh alert investigation toolkit | [toolkit/](toolkit/) | ✅ **Unit Tested** *(Live API pending)* |
| 12 | Incident report templates | [templates/incident-reports/](templates/incident-reports/) | ✅ **Complete (2 templates)** |
| 13 | Genuine screenshot collection guide | [docs/screenshots/screenshot-collection-guide.md](docs/screenshots/screenshot-collection-guide.md) | ✅ **Complete** *(Captures pending live lab)* |
| 14 | Troubleshooting documentation | [docs/troubleshooting.md](docs/troubleshooting.md) | ✅ **Complete** |
| 15 | GitHub-ready `.gitignore` (secrets & logs excluded) | [.gitignore](.gitignore) | ✅ **Complete (Phase 1)** |

---

## 💻 Local Environment Summary

Inspected on **2026-12-25** prior to selecting deployment commands (full details in [docs/environment-assessment.md](docs/environment-assessment.md)):

| Component | Detected Value | Lab Readiness |
|---|---|---|
| **Host OS** | Windows 11 Home Single Language (`10.0.26300`, 64-bit) | ✅ Ready (use VirtualBox; Hyper-V Manager unavailable on Home) |
| **CPU** | Intel Core Ultra 9 185H (16 Cores / 22 Threads) | ✅ Plenty of compute for 3–4 concurrent VMs |
| **RAM** | 31.43 GB total (~14.76 GB free at check time) | ✅ Comfortable for Wazuh server + Windows/Linux endpoints |
| **Disk (`C:`)** | 666.53 GB free / ~951.65 GB total | ✅ Exceeds Wazuh 5.0 Quickstart requirement (120 GB) |
| **VirtualBox** | `7.2.18r175117` installed *(not on system PATH)* | ✅ Ready — existing VMs preserved (`kali linux`, `vm`, `Ubuntu`) |
| **Git & Python** | Git `2.56.1` • Python `3.11.9` | ✅ Ready for repo versioning & alert toolkit |
| **WSL** | Not registered (`REGDB_E_CLASSNOTREG`) | ℹ️ Not needed when deploying with VirtualBox |
| **Wazuh** | **Not yet installed** (not assumed present) | ⏳ Scheduled for Phase 2 |

> ⚠️ **Pre-deployment check:** CIM reported `VirtualizationFirmwareEnabled: False`. Before starting VMs in Phase 2, confirm hardware virtualization status inside **Task Manager → Performance → CPU → Virtualization**.

---

## 🗂️ Repository Structure

```text
Enterprise-SOC-Home-Lab-Wazuh/
├── assets/
│   ├── architecture-diagram.svg    # Vector SOC architecture diagram (Wazuh 5.0)
│   └── banner.jpg                  # Original project README banner
├── configs/
│   ├── linux-agent/                # Sanitized Linux agent config templates (Phase 3)
│   ├── manager/                    # Sanitized Wazuh 5.0 manager templates (Phase 2)
│   └── windows-agent/              # Sanitized Windows agent config templates (Phase 3)
├── docs/
│   ├── agents/                     # Windows & Linux onboarding guides (Phase 3)
│   ├── installation/               # Ubuntu & Wazuh 5.0 install guides (Phase 2)
│   ├── mitre/                      # MITRE ATT&CK matrix & coverage notes (Phase 4)
│   ├── screenshots/                # Genuine screenshot capture checklist (Phase 6)
│   ├── architecture.md             # Full architecture, ports, 5.0 vs 4.x & glossary
│   ├── environment-assessment.md   # Inspected local host specs & VM sizing plan
│   └── troubleshooting.md          # VirtualBox, Wazuh 5.0, Agent & Toolkit fixes
├── logs/                           # Ignored by Git (local raw logs only)
├── playbooks/                      # SOC L1 triage & IR playbooks (Phase 5)
├── rules/
│   ├── custom-rules/               # Original custom detection rules (Phase 4)
│   └── decoders/                   # Custom decoder definitions (Phase 4)
├── screenshots/
│   ├── 01-installation/            # Real install screenshots (added after deployment)
│   ├── 02-agents/                  # Real connected agent screenshots
│   ├── 03-detections/              # Real rule trigger screenshots
│   └── 04-investigations/          # Real triage & toolkit output screenshots
├── templates/
│   └── incident-reports/           # Reusable SOC incident report templates (Phase 5)
├── testing/
│   ├── results/                    # Ignored by Git (raw test output)
│   └── scenarios/                  # Safe, controlled attack simulation guides (Phase 4)
├── toolkit/
│   └── tests/                      # Python alert investigation CLI & unit tests (Phase 5)
├── .env.example                    # Credential placeholder template (never commit .env)
├── .gitignore                      # Blocks secrets, keys, certs, VMs, and raw logs
└── README.md                       # Project overview (this file)
```

---

## 🗺️ Phased Roadmap

Each phase ends with verification commands and waits for manual review before advancing.

- **Phase 1 — Foundation & Architecture** ✅ *(Current)*: Environment inspection, folder layout, `.gitignore`, `.env.example`, banner, architecture diagram, and baseline README.
- **Phase 2 — Documentation & Server Deployment** 🔄 *(Docs Complete / Live Deploy Pending)*: [Ubuntu VM setup](docs/installation/01-ubuntu-vm-setup.md), [Wazuh 5.0.0 Quickstart guide](docs/installation/02-wazuh-5.0-install.md), sanitized manager templates, and user-side live deployment verification.
- **Phase 3 — Endpoint Agent Integration** 🔄 *(Docs Complete / Enrollment Pending)*: [Linux agent + `auditd` guide](docs/agents/01-linux-agent-integration.md), [Windows agent + Sysmon guide](docs/agents/02-windows-agent-integration.md), and sanitized `<localfile>` snippets.
- **Phase 4 — Detection Engineering & Testing** 🔄 *(Rules & Docs Ready / Live Test Pending)*: 5 original Sigma-compatible YAML rules, 1 WCS YAML decoder, [controlled test scenarios](testing/scenarios/01-controlled-detection-tests.md), and [MITRE ATT&CK mapping](docs/mitre/mitre-attack-mapping.md).
- **Phase 5 — SOC Operations & Toolkit** ✅ *(Complete / Live API Pending)*: [4 L1 triage & IR playbooks](playbooks/), [2 blank incident report templates](templates/incident-reports/), and the stdlib-only [Python 3.11 investigation toolkit](toolkit/) with passing unit tests.
- **Phase 6 — Evidence, Troubleshooting & Portfolio Polish** ✅ *(Docs Complete / Real Screenshots Pending)*: [Screenshot collection guide](docs/screenshots/screenshot-collection-guide.md), [troubleshooting guide](docs/troubleshooting.md), and pre-GitHub security/link audit.

### Live Deployment Order (Run When Ready)
1. Confirm **Virtualization: Enabled** in Task Manager → Performance → CPU.
2. Build `wazuh-srv-01` using [01-ubuntu-vm-setup.md](docs/installation/01-ubuntu-vm-setup.md).
3. Install Wazuh 5.0.0 using [02-wazuh-5.0-install.md](docs/installation/02-wazuh-5.0-install.md) & take snapshot `02-wazuh-5.0-healthy`.
4. Onboard `lin-ep-01` ([Linux guide](docs/agents/01-linux-agent-integration.md)) and `win-ep-01` ([Windows guide](docs/agents/02-windows-agent-integration.md)).
5. Run safe tests from [01-controlled-detection-tests.md](testing/scenarios/01-controlled-detection-tests.md) and log real results.
6. Capture genuine redacted screenshots per [screenshot-collection-guide.md](docs/screenshots/screenshot-collection-guide.md), embed them in this README, and perform a final review before pushing to GitHub.

> **GitHub Publishing Policy:** No `git push` or remote publishing will be performed until the entire project is verified, scrubbed of secrets, and explicitly approved.

---

## 🛡️ Ethics & Integrity Statement

- **Authorized Lab Only:** All detection tests run strictly inside an isolated, self-owned VirtualBox home lab (`192.168.56.0/24`).
- **No Fabricated Evidence:** Placeholder folders remain empty (tracked via `.gitkeep`) until real screenshots, logs, and rule triggers are generated from the deployed lab.
- **Secrets Protection:** Passwords, certificates, `.env` files, API tokens, and raw alert dumps are excluded via [.gitignore](.gitignore). Only [.env.example](.env.example) with placeholder values is stored in the repository.

---

## 📚 Official References

- [Wazuh Documentation (Current — 5.0)](https://documentation.wazuh.com/current/index.html)
- [Wazuh 5.0 Quickstart Guide](https://documentation.wazuh.com/current/quickstart.html)
- [Wazuh 5.0 Architecture Overview](https://documentation.wazuh.com/current/getting-started/architecture.html)
- [MITRE ATT&CK Enterprise Matrix](https://attack.mitre.org/)
- Reference Inspiration: [THeOLdMAn48/Enterprise-SOC-Detection-and-Response-Wazuh](https://github.com/THeOLdMAn48/Enterprise-SOC-Detection-and-Response-Wazuh)
