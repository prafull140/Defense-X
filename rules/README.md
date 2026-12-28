# Custom Detection Rules & WCS Decoders (Wazuh 5.0)

> **Status:** `EXPERIMENTAL / PENDING LIVE LAB VALIDATION`  
> **Official Reference:** [Wazuh 5.0 Detection Rules & Decoders](https://documentation.wazuh.com/current/)

In **Wazuh 5.0**, custom detection logic uses **Sigma-compatible YAML rules** evaluated inside the **Wazuh Indexer (Security Analytics)**, while custom log parsing uses **YAML WCS (Wazuh Common Schema) decoders** (`check` → `parse` → `normalize`).

---

## Inventory

### Custom Detection Rules (`rules/custom-rules/`)

| File | Severity | Platform | MITRE ATT&CK | Live Test Status |
|---|---|---|---|---|
| [linux_ssh_bruteforce.yml](custom-rules/linux_ssh_bruteforce.yml) | Medium | Linux | `T1110.001` | ⏳ Pending |
| [linux_suspicious_sudo_shell.yml](custom-rules/linux_suspicious_sudo_shell.yml) | High | Linux | `T1548.003` | ⏳ Pending |
| [windows_encoded_powershell.yml](custom-rules/windows_encoded_powershell.yml) | High | Windows | `T1059.001`, `T1027` | ⏳ Pending |
| [windows_local_admin_creation.yml](custom-rules/windows_local_admin_creation.yml) | High | Windows | `T1098`, `T1136.001` | ⏳ Pending |
| [cross_platform_fim_canary.yml](custom-rules/cross_platform_fim_canary.yml) | Medium | Linux & Windows | `T1565.001` | ⏳ Pending |

### Custom WCS Decoder (`rules/decoders/`)

| File | Log Source | Live Test Status |
|---|---|---|
| [soc_lab_app_decoder.yml](decoders/soc_lab_app_decoder.yml) | `/var/log/soc-lab/app.log` | ⏳ Pending |

---

## Beginner Workflow: How to Load & Promote Rules in Wazuh 5.0

1. **Validate YAML syntax locally** (catches typos and indentation mistakes):
   ```powershell
   python -c "import glob, yaml; [yaml.safe_load(open(f, encoding='utf-8')) for f in glob.glob('rules/**/*.yml', recursive=True)]; print('All YAML files valid!')"
   ```
2. **Import into Wazuh 5.0 Draft/Custom Space** via the Wazuh Dashboard (*Security Analytics / Threat Detection Rules*) so you can test safely without modifying built-in vendor rules.
3. **Run the safe test procedure** in [01-controlled-detection-tests.md](../testing/scenarios/01-controlled-detection-tests.md).
4. **Tune field names** if your live Wazuh 5.0 endpoint schema uses a slightly different field name (check the raw indexed JSON event in **Discover** first!).
5. **Promote from `experimental` → `test`/`stable`** *only after* verifying real true-positive hits and documenting false positives.

> **Important Honesty Note:** None of these rules are marked `stable` yet because they have not yet been executed against live `lin-ep-01` or `win-ep-01` telemetry.
