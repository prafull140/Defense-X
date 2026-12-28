# SOC Home Lab Architecture — Wazuh 5.0

> **Status:** `PLANNED` (Design completed in Phase 1; live deployment pending Phase 2 confirmation.)  
> **Primary Reference:** [Official Wazuh 5.0 Documentation](https://documentation.wazuh.com/current/getting-started/architecture.html)

This document explains how all components of the **Enterprise SOC Home Lab** communicate, why the lab uses **Wazuh 5.0** architecture, and how key security concepts work in beginner-friendly terms.

---

## 1. Visual Architecture Diagram

A high-resolution vector diagram is maintained at [assets/architecture-diagram.svg](../assets/architecture-diagram.svg). Below is the Mermaid version so it renders interactively on GitHub and inside VS Code.

```mermaid
flowchart LR
    subgraph ENDPOINTS["Monitored Endpoints (Host-Only 192.168.56.0/24)"]
        WIN["Windows Endpoint VM<br/>Planned IP: 192.168.56.20<br/>Wazuh 5.x Agent + Event Logs + Sysmon"]
        LIN["Linux Endpoint VM<br/>Planned IP: 192.168.56.30<br/>Wazuh 5.x Agent + auth.log + auditd"]
    end

    subgraph WAZUH["Wazuh 5.0 All-in-One Server VM (Ubuntu 24.04 LTS — 192.168.56.10)"]
        MGR["Wazuh Manager<br/>• Agent HTTPS Channel :1517<br/>• WCS YAML Decoders & Normalization<br/>• IOC / GeoIP Enrichment<br/>• Management API :55000"]
        IDX["Wazuh Indexer (OpenSearch 3)<br/>• Event & Inventory Storage :9200<br/>• Security Analytics Engine<br/>• Sigma-Compatible YAML Rules"]
        DASH["Wazuh Dashboard (OpenSearch Dashboards 3)<br/>• Web SOC Console :443<br/>• Triage, Hunting & Reports"]
    end

    subgraph ANALYST["Analyst Workstation (Windows 11 Host)"]
        WEB["Web Browser<br/>SOC Alert Triage"]
        PY["Python 3.11 Toolkit<br/>(Planned — Phase 5)"]
    end

    WIN -->|"HTTPS 1517/TCP"| MGR
    LIN -->|"HTTPS 1517/TCP"| MGR
    MGR -->|"Direct TLS Indexer Connector"| IDX
    DASH -->|"HTTPS Queries :9200"| IDX
    DASH -->|"Management API :55000"| MGR
    WEB -->|"HTTPS :443"| DASH
    PY -.->|"REST API :55000 / Indexer :9200"| MGR
```

---

## 2. The Wazuh 5.0 Data Pipeline

Every security event inside Wazuh 5.0 follows four clear stages:

1. **Collect (Wazuh Agent):**  
   Lightweight software installed on each endpoint gathers OS security logs, File Integrity Monitoring (FIM) changes, process events (Sysmon on Windows / `auditd` on Linux), and system inventory.
2. **Normalize (Wazuh Manager):**  
   The Manager receives encrypted logs over `1517/TCP`, parses raw text into structured fields using **Wazuh Common Schema (WCS)** YAML decoders, and enriches events with threat intelligence (IOCs) and GeoIP metadata.
3. **Store (Wazuh Indexer):**  
   Powered by **OpenSearch 3**, the Indexer receives normalized events directly from the Manager via a TLS-secured indexer connector (**no Filebeat required**).
4. **Detect (Security Analytics on the Indexer):**  
   Detection logic runs inside the Indexer using **Sigma-compatible YAML rules** mapped to MITRE ATT&CK tactics and techniques, producing actionable security findings visible in the **Wazuh Dashboard**.

---

## 3. Wazuh 5.0 vs. Legacy Wazuh 4.x (Important Differences)

Many older tutorials and GitHub repos still document Wazuh 4.x. Keep these architectural changes in mind when following guides:

| Feature | Wazuh 4.x (Legacy) | Wazuh 5.0 (Current Official) |
|---|---|---|
| **Agent → Manager Port** | `1514/TCP` (events) + `1515/TCP` (enrollment) | `1517/TCP` (unified encrypted HTTPS channel) |
| **Legacy Agent Support** | Native | Optional backward-compatibility listener on `1514/TCP` |
| **Manager Config File** | `/var/ossec/etc/ossec.conf` | `/etc/wazuh-manager/wazuh-manager.conf` |
| **Log Forwarding to Indexer** | Filebeat | Direct Manager **Indexer Connector** (no Filebeat) |
| **Indexer Engine** | OpenSearch 2.x | OpenSearch 3.x |
| **Custom Detection Rules** | XML rules (`/var/ossec/etc/rules/`) | Sigma-compatible YAML rules via Security Analytics |
| **Decoders / Normalization** | XML decoders (`analysisd`) | YAML WCS-aligned decoders |
| **Supported Ubuntu LTS** | 20.04 / 22.04 / 24.04 | **24.04 LTS**, **26.04 LTS** |

> **Why this matters for a portfolio:** Building on Wazuh 5.0 demonstrates up-to-date detection engineering skills (Sigma-style YAML, WCS normalization, OpenSearch 3) while understanding legacy 4.x concepts for real-world migrations.

---

## 4. Planned Network & IP Addressing Scheme

Using **VirtualBox 7.2**, every lab VM should use a **dual-adapter layout** for safe isolation:

- **Adapter 1 — Host-Only (`VirtualBox Host-Only Ethernet Adapter`, `192.168.56.0/24`):** Private internal lab network so VMs communicate with each other and your host browser **without exposing Wazuh to your home Wi-Fi or the internet**.
- **Adapter 2 — NAT:** Outbound-only internet access solely for OS updates, package installs, and Wazuh CTI feeds. *(Optional: disable NAT on target VMs during attack simulations for strict containment.)*

| VM Role | Planned Hostname | Planned OS | Planned Host-Only IP | Purpose |
|---|---|---|---|---|
| **SIEM Server** | `wazuh-srv-01` | Ubuntu 24.04 LTS Server | `192.168.56.10` | Wazuh Manager + Indexer + Dashboard (All-in-One) |
| **Windows Target** | `win-ep-01` | Windows 10/11 Eval | `192.168.56.20` | Windows Event Log, PowerShell & Sysmon telemetry |
| **Linux Target** | `lin-ep-01` | Ubuntu 24.04 LTS | `192.168.56.30` | SSH, `auth.log`, `sudo`, `auditd` & FIM telemetry |
| **Red-Team / Tester** *(Optional)* | `kali linux` *(existing VM)* | Kali Linux | `192.168.56.40` | Controlled, authorized detection testing (Phase 4) |

> **Note:** IP addresses above are RFC 1918 private lab examples. Final assigned IPs will be documented after Phase 2 verification.

---

## 5. Firewall & Port Matrix

| Source | Destination | Port / Protocol | Purpose |
|---|---|---|---|
| Endpoint Agents | Wazuh Manager (`192.168.56.10`) | `1517/TCP` (HTTPS) | Enrollment, event telemetry, state sync & upgrades |
| Endpoint Agents *(legacy only)* | Wazuh Manager | `1514/TCP` | Optional Wazuh 4.x agent compatibility |
| Analyst Browser (Host) | Wazuh Dashboard (`192.168.56.10`) | `443/TCP` (HTTPS) | Web UI access for SOC monitoring & triage |
| Analyst Toolkit / Dashboard | Wazuh Manager API | `55000/TCP` (HTTPS) | Remote agent management & API queries |
| Manager / Dashboard / Toolkit | Wazuh Indexer | `9200/TCP` (TLS) | Event storage, search & Security Analytics |
| Host Admin (optional) | Linux VMs | `22/TCP` (SSH) | Remote administration during setup |

*Per official Wazuh 5.0 Quickstart guidance, only `443/TCP` and `1517/TCP` need to be opened externally on the host firewall for standard agent + UI operations.*

---

## 6. Beginner-Friendly Glossary

| Term | Plain-English Meaning |
|---|---|
| **SIEM** | *Security Information and Event Management* — a central system that collects logs from many computers so analysts can spot suspicious activity in one place. |
| **XDR** | *Extended Detection and Response* — adds endpoint inspection (file changes, vulnerabilities, posture) on top of log collection. |
| **Wazuh Agent** | A small background service installed on a laptop or server that quietly sends security logs to the Wazuh Manager. |
| **WCS (Wazuh Common Schema)** | A shared naming convention for log fields (like `source.ip` or `user.name`) so Windows and Linux logs can be searched the same way. |
| **Sigma Rule** | A vendor-neutral YAML format for writing threat detection rules that anyone can read and share across SIEM platforms. |
| **MITRE ATT&CK** | A public catalog of real-world attacker tactics and techniques (e.g., *Brute Force — T1110*) used to label and measure detection coverage. |
| **Host-Only Network** | A private virtual network inside VirtualBox that connects your VMs and host PC without exposing vulnerable test machines to the internet. |
| **FIM** | *File Integrity Monitoring* — alerts when important files are created, changed, or deleted. |
