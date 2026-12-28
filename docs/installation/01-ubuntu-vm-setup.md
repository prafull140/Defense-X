# Step 1: Ubuntu 26.04 LTS Server VM Setup (VirtualBox 7.2)

> **Status:** `READY TO EXECUTE` *(VM not yet created — live deployment pending user execution)*  
> **Safety Note:** This guide creates a **brand-new** VM named `wazuh-srv-01` so your existing VirtualBox VMs (`kali  linux`, `vm`, and `Ubuntu`) stay completely untouched.

---

## 1. Pre-Flight Checklist (Tailored to Your Local Machine)

From our Phase 1 & Phase 2 inspections, you already have:
- **Oracle VirtualBox `7.2.18`** installed at `C:\Program Files\Oracle\VirtualBox\`
- **Host-Only Network** already active (`VirtualBox Host-Only Ethernet Adapter`, IP `192.168.56.1/24`, DHCP **Disabled**)
- **Ubuntu ISO already downloaded:** `C:\Users\disha\Downloads\ubuntu-26.04.1-desktop-amd64.iso` (`6.04 GB`)
  - **Good news:** Official [Wazuh 5.0 Quickstart docs](https://documentation.wazuh.com/current/quickstart.html) support **Ubuntu 24.04 LTS** and **Ubuntu 26.04 LTS**!
  - *(Optional tip: Desktop ISO gives you a friendly GUI. If you ever prefer a lighter headless VM using ~1 GB less RAM, you can download Ubuntu 24.04 LTS Server ISO later — not required to start.)*

Before booting the VM, verify **hardware virtualization** in Windows:
1. Press `Ctrl + Shift + Esc` to open **Task Manager**.
2. Click **Performance** → **CPU**.
3. Confirm **Virtualization:** says **Enabled** (bottom right).  
   *(If it says **Disabled**, enable Intel VT-x / Virtualization Technology in your BIOS/UEFI before proceeding.)*

---

## 2. Create the `wazuh-srv-01` Virtual Machine in VirtualBox

Open **Oracle VirtualBox** → click **New**:

| Setting | Value | Why This Value? |
|---|---|---|
| **Name** | `wazuh-srv-01` | Clearly identifies your SIEM server VM |
| **ISO Image** | `C:\Users\disha\Downloads\ubuntu-26.04.1-desktop-amd64.iso` | Uses the ISO already on your PC |
| **Skip Unattended Installation** | ✅ **Check this box** | Lets you choose hostname, user & disk cleanly |
| **Base Memory (RAM)** | **8192 MB (8 GB)** *(or 10240 MB if Desktop feels snug)* | Official Wazuh 5.0 minimum for 1–25 agents |
| **Processors (CPUs)** | **4 CPUs** | Matches official Wazuh 5.0 Quickstart requirement |
| **Virtual Hard Disk** | **120 GB** *(leave "Pre-allocate Full Size" unchecked)* | Dynamic `.vdi` grows only as data is written; meets 90-day requirement |

---

## 3. Configure Dual Network Adapters (Critical for Lab Isolation)

Select **`wazuh-srv-01`** → **Settings** → **Network**:

- **Adapter 1 (Internet for updates & package downloads):**
  - Check **Enable Network Adapter**
  - Attached to: **NAT**
- **Adapter 2 (Private Lab Network — no Wi-Fi exposure):**
  - Check **Enable Network Adapter**
  - Attached to: **Host-only Adapter**
  - Name: **VirtualBox Host-Only Ethernet Adapter**

> **Plain-English explanation:** Think of **Adapter 1 (NAT)** as a one-way door so Ubuntu can download Wazuh packages safely, and **Adapter 2 (Host-Only)** as a private cable connecting only your Windows host PC and your lab VMs (`192.168.56.x`).

---

## 4. Install Ubuntu 26.04 LTS

1. Click **Start** on `wazuh-srv-01` and choose **Try or Install Ubuntu**.
2. Select your language & keyboard layout.
3. Choose **Interactive installation** → **Default selection** *(you don't need extra office apps)*.
4. Choose **Erase disk and install Ubuntu** *(this only formats the new 120 GB virtual disk — never your real Windows `C:` drive!)*.
5. Create your local user account:
   - **Your name / username:** e.g., `socadmin`
   - **Computer's name (hostname):** `wazuh-srv-01`
   - **Password:** Choose a strong password and store it in your password manager (**never write it in repo files!**)
6. Complete installation and click **Restart Now**.

---

## 5. Update Ubuntu & Enable SSH

Once logged into `wazuh-srv-01`, open a **Terminal** (`Ctrl + Alt + T`) and run:

```bash
# Refresh the list of available software packages and install security updates
sudo apt update && sudo apt upgrade -y

# Install handy admin utilities (SSH server, curl, net-tools, firewall)
sudo apt install -y openssh-server curl ufw ca-certificates

# Start SSH automatically on boot so you can manage the VM from Windows PowerShell
sudo systemctl enable --now ssh
```

**Beginner breakdown:**
- `sudo` runs a command with administrator privileges.
- `apt update && apt upgrade -y` updates Ubuntu's package list and patches known bugs before installing Wazuh.
- `openssh-server` lets you copy-paste commands comfortably from Windows Terminal / PowerShell into Ubuntu!

---

## 6. Configure Static IP (`192.168.56.10`) on the Host-Only Adapter

Because VirtualBox's Host-Only DHCP server is **Disabled** on your machine, Ubuntu won't automatically receive an IP on Adapter 2 — let's assign a fixed, permanent IP (`192.168.56.10`).

First, identify the exact interface name of Adapter 2:

```bash
# Shows all network interfaces and their current IP addresses
ip -br addr
```

Look for the second Ethernet interface (commonly `enp0s8`, while Adapter 1 NAT is usually `enp0s3` and has a `10.0.2.x` IP).

### Option A — Quick GUI Method (Recommended for Ubuntu Desktop)
1. Click the top-right system menu → **Settings** → **Network**.
2. Find the second **Wired** connection (the one with *no IP* or disconnected).
3. Click the **gear icon** → **IPv4** tab.
4. Select **Manual**:
   - **Address:** `192.168.56.10`
   - **Netmask:** `255.255.255.0`
   - **Gateway:** *(leave blank — NAT adapter handles internet!)*
   - **DNS:** *(leave blank)*
5. Click **Apply**, then toggle the connection **OFF → ON**.

### Option B — CLI Method (Netplan / Works on Both Desktop & Server)
Replace `enp0s8` below if `ip -br addr` showed a different name:

```bash
sudo tee /etc/netplan/99-hostonly-static.yaml > /dev/null <<'EOF'
network:
  version: 2
  ethernets:
    enp0s8:
      dhcp4: false
      addresses:
        - 192.168.56.10/24
EOF

# Restrict file permissions (Netplan expects owner-only read/write)
sudo chmod 600 /etc/netplan/99-hostonly-static.yaml

# Test and apply the network configuration
sudo netplan apply
```

---

## 7. Verify Connectivity & Take Clean Snapshot

From **Ubuntu**:

```bash
# Confirm static IP 192.168.56.10 is assigned
ip -br addr

# Confirm internet access works via Adapter 1 (NAT)
curl -I https://packages.wazuh.com | head -n 1

# Confirm Windows host (192.168.56.1) is reachable (Ctrl+C to stop after 3 replies)
ping -c 3 192.168.56.1
```

From **Windows PowerShell** (optional — confirms SSH works!):

```powershell
# Replace 'socadmin' with the username you created in Ubuntu
ssh socadmin@192.168.56.10
```

> **Wait — take a VirtualBox Snapshot now!**  
> Shut down or pause `wazuh-srv-01` → VirtualBox → **Snapshots** → **Take** → name it **`01-clean-ubuntu-base`**.  
> If anything ever goes wrong during Wazuh setup, you can roll back in 5 seconds instead of reinstalling Ubuntu!

---

## Next Step

Once `ping 192.168.56.1` and `curl -I https://packages.wazuh.com` both succeed, continue to [02-wazuh-5.0-install.md](02-wazuh-5.0-install.md).
