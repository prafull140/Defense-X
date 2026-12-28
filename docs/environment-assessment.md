# Local Environment Assessment

> **Inspection Date:** 2026-12-25  
> **Purpose:** Verify host hardware, operating system, virtualization tools, and existing VMs *before* selecting installation commands or creating virtual machines.

---

## 1. Host Machine Specifications

| Property | Detected Value | Assessment |
|---|---|---|
| **Operating System** | Microsoft Windows 11 Home Single Language | Home edition does **not** include Hyper-V Manager; use **VirtualBox** (already installed). |
| **OS Build / Arch** | `10.0.26300` (64-bit) | Supported host for VirtualBox 7.2 and modern guest VMs. |
| **Processor** | Intel Core Ultra 9 185H | **16 cores / 22 logical processors** — excellent headroom for a multi-VM SOC lab. |
| **Memory (RAM)** | **31.43 GB total** (14.76 GB free at inspection) | Strong capacity. Close heavy browser tabs/apps when running all lab VMs concurrently. |
| **Storage (`C:`)** | **666.53 GB free** (285.12 GB used) | Plenty of disk space for a Wazuh server (120 GB thin-provisioned) plus endpoint VMs. |
| **PowerShell** | `5.1.26100.10248` | Built-in Windows PowerShell available for Windows agent & verification scripts. |

---

## 2. Installed Tooling Check

| Tool | Status | Location / Version | Notes |
|---|---|---|---|
| **Git** | ✅ Installed | `git version 2.56.1.windows.1` | Ready for local version control (no GitHub push yet). |
| **Python** | ✅ Installed | `Python 3.11.9` (`...\Python311\python.exe`) | Ready for the Phase 5 alert investigation toolkit. |
| **Pillow (PIL)** | ✅ Installed | `13.0.0` | Optional helper for image inspection/cropping if needed. |
| **VS Code** | ✅ Installed | `...\Microsoft VS Code\bin\code.cmd` | Convenient editor for docs, YAML rules, and Python scripts. |
| **Oracle VirtualBox** | ✅ Installed | `7.2.18r175117` (`C:\Program Files\Oracle\VirtualBox\VBoxManage.exe`) | Installed, though **not currently on Windows `PATH`**. |
| **VMware Workstation** | ❌ Not found | — | Not required; VirtualBox covers all lab needs. |
| **Docker Desktop** | ❌ Not found | — | Not required for the VM-based lab architecture. |
| **WSL** | ⚠️ Not registered | `Wsl/CallMsi/Install/REGDB_E_CLASSNOTREG` | Not required because VirtualBox hosts the Linux VMs. |
| **Wazuh** | ❌ Not installed locally | — | To be deployed inside a dedicated Ubuntu VM in Phase 2. |

---

## 3. Existing VirtualBox VMs (Preserved Untouched)

Running `VBoxManage.exe list vms` found three existing VMs:

| VM Name | UUID | Phase 2 Recommendation |
|---|---|---|
| `kali  linux` | `83ee09f5-8682-4f5b-9017-0d54dcacbe4f` | Keep untouched; potential optional attacker VM for Phase 4 controlled testing. *(Note the double space in the VM name!)* |
| `vm` | `f327d381-3035-4410-a445-875f026c56c2` | Keep untouched until purpose is confirmed. |
| `Ubuntu` | `f8b50f4b-6e99-4d83-9199-bbca79b694ce` | Inspect before reusing — do **not** overwrite existing work or assume Wazuh is installed on it. |

> **Safety Rule:** No existing VM will be modified, reconfigured, or deleted without explicit confirmation.

---

## 4. Hardware Virtualization Check (Action Required Before Phase 2)

During inspection, Windows CIM reported:

```text
VirtualizationFirmwareEnabled : False
```

On Windows 11 systems, this often happens for one of two reasons:
1. **Virtualization-Based Security (VBS) / Memory Integrity** is active, which can make CIM report `False` even when Intel VT-x is enabled in BIOS — VirtualBox 7.2 can still run VMs using the Hyper-V fallback API (`WHv`), though with slightly reduced performance.
2. **Intel VT-x is disabled in BIOS/UEFI**, which prevents 64-bit VMs from running at optimal speed or at all.

**How to check (takes 10 seconds):**
1. Press `Ctrl + Shift + Esc` to open **Task Manager**.
2. Click **Performance** → **CPU**.
3. Look at the bottom-right label **Virtualization:** — confirm whether it says **Enabled** or **Disabled**.

---

## 5. Recommended VM Sizing Plan (Fits Your 32 GB RAM / 666 GB Free Disk)

Based on the [official Wazuh 5.0 Quickstart requirements](https://documentation.wazuh.com/current/quickstart.html) for 1–25 agents (`4 vCPU`, `8 GB RAM`, `120 GB storage`):

| VM | vCPU | RAM | Disk (Dynamic/Thin) | Purpose |
|---|---:|---:|---:|---|
| **`wazuh-srv-01` (Ubuntu 24.04 LTS Server)** | 4 | 8 GB | 120 GB | Wazuh 5.0 All-in-One (Manager + Indexer + Dashboard) |
| **`lin-ep-01` (Ubuntu 24.04 LTS)** | 2 | 2–4 GB | 25 GB | Linux monitored endpoint |
| **`win-ep-01` (Windows 10/11 Eval)** | 4 | 4 GB | 60 GB | Windows monitored endpoint *(optional to start concurrently)* |
| **Host OS Overhead (Windows 11)** | — | ~8–10 GB | — | Smooth desktop + browser + VS Code usage |
| **Total (All 3 Lab VMs Running)** | **10** | **14–16 GB** | **~205 GB max** | Leaves ~16 GB RAM and ~460 GB disk headroom |

*(Dynamic `.vdi` disks only consume the space actually written inside the VM, so initial disk usage will be far smaller than 205 GB.)*

---

## 6. Key Decision Before Phase 2 Begins

Please confirm these three items when replying:
1. **Wazuh Version:** Proceed with **Wazuh 5.0.0** (latest official, Sigma/YAML rules, port `1517/TCP`) — or do you prefer legacy **Wazuh 4.14.x** (XML rules, ports `1514`/`1515`) to match older tutorials?
2. **Ubuntu Server VM:** Create a **fresh** Ubuntu 24.04 LTS Server VM (`wazuh-srv-01`) so your existing `Ubuntu` VM stays safe, or inspect your existing `Ubuntu` VM first?
3. **Virtualization Status:** What does **Task Manager → Performance → CPU → Virtualization** show (`Enabled` or `Disabled`)?
