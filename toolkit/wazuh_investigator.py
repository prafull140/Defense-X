#!/usr/bin/env python3
"""Wazuh Alert Investigation Toolkit (Python 3.11+ stdlib only).

Beginner-friendly CLI helper for SOC Analyst L1 workflows:
  1. analyze-file : Summarize real exported Wazuh 5.0/4.x JSON or JSONL alert files
                    and optionally write a sanitized Markdown summary report.
  2. decode-ps    : Safely decode Base64 UTF-16LE PowerShell -EncodedCommand strings
                    offline WITHOUT executing anything.
  3. api-status   : Check connectivity to your local Wazuh 5.0 Manager REST API
                    using credentials loaded from environment variables / local .env.

Zero third-party packages required. Never hardcode real credentials in this file.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def get_nested(data: dict[str, Any], path: str, default: Any = None) -> Any:
    """Safely fetch a dotted key path from a nested dictionary."""
    cur: Any = data
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return default
    return cur


def load_alerts_from_file(filepath: Path) -> list[dict[str, Any]]:
    """Load alerts from JSON (array or OpenSearch hits) or newline-delimited JSONL."""
    text = filepath.read_text(encoding="utf-8").strip()
    if not text:
        return []

    # Try full JSON document first
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = None

    if isinstance(parsed, list):
        return [item for item in parsed if isinstance(item, dict)]

    if isinstance(parsed, dict):
        # Support OpenSearch/Indexer search response shape: {"hits": {"hits": [{"_source": ...}]}}
        hits = get_nested(parsed, "hits.hits")
        if isinstance(hits, list):
            return [
                hit["_source"]
                for hit in hits
                if isinstance(hit, dict) and isinstance(hit.get("_source"), dict)
            ]
        return [parsed]

    # Fall back to JSONL (one JSON object per line)
    alerts: list[dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {line_no} of {filepath}: {exc}") from exc
        if isinstance(obj, dict):
            alerts.append(obj)
    return alerts


def normalize_severity(alert: dict[str, Any]) -> str:
    """Normalize alert severity across Wazuh 5.0 (WCS/Sigma) and legacy 4.x schemas."""
    # Check textual severity fields first (Wazuh 5.0 / Sigma / OpenSearch)
    for key in ("rule.level_name", "severity", "event.severity", "finding.severity", "log.level"):
        val = get_nested(alert, key)
        if isinstance(val, str) and val.strip():
            lowered = val.strip().lower()
            if lowered in ("critical", "high", "medium", "low", "info", "informational"):
                return "info" if lowered == "informational" else lowered

    # Check numeric rule.level (Wazuh 4.x style 0-15)
    level = get_nested(alert, "rule.level")
    if isinstance(level, (int, float)):
        if level >= 12:
            return "critical"
        if level >= 8:
            return "high"
        if level >= 5:
            return "medium"
        return "low"

    return "unknown"


def extract_mitre_ids(alert: dict[str, Any]) -> list[str]:
    """Extract MITRE ATT&CK technique IDs from WCS, Sigma tags, or legacy 4.x fields."""
    ids: list[str] = []

    def _add(val: Any) -> None:
        if isinstance(val, str):
            clean = val.strip().upper()
            if clean.startswith("ATTACK.T"):
                clean = clean.replace("ATTACK.", "", 1)
            if clean.startswith("T") and any(ch.isdigit() for ch in clean):
                ids.append(clean)
        elif isinstance(val, list):
            for item in val:
                _add(item)

    _add(get_nested(alert, "threat.technique.id"))
    _add(get_nested(alert, "rule.mitre.id"))
    _add(get_nested(alert, "rule.tags"))
    _add(get_nested(alert, "tags"))
    return sorted(set(ids))


def summarize_alerts(alerts: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate key SOC triage statistics from a list of alert dicts."""
    severities: Counter[str] = Counter()
    rules: Counter[str] = Counter()
    agents: Counter[str] = Counter()
    mitre: Counter[str] = Counter()
    source_ips: Counter[str] = Counter()

    for alert in alerts:
        severities[normalize_severity(alert)] += 1

        rule_name = (
            get_nested(alert, "rule.name")
            or get_nested(alert, "rule.title")
            or get_nested(alert, "rule.description")
            or get_nested(alert, "finding.title")
            or "unnamed_rule"
        )
        rules[str(rule_name)] += 1

        agent_name = (
            get_nested(alert, "agent.name")
            or get_nested(alert, "host.name")
            or "unknown_agent"
        )
        agents[str(agent_name)] += 1

        for tid in extract_mitre_ids(alert):
            mitre[tid] += 1

        src_ip = (
            get_nested(alert, "source.ip")
            or get_nested(alert, "data.srcip")
            or get_nested(alert, "source.address")
        )
        if src_ip:
            source_ips[str(src_ip)] += 1

    return {
        "total_alerts": len(alerts),
        "severities": dict(severities.most_common()),
        "top_rules": rules.most_common(10),
        "top_agents": agents.most_common(10),
        "mitre_techniques": mitre.most_common(10),
        "top_source_ips": source_ips.most_common(10),
    }


def render_markdown_report(summary: dict[str, Any], source_name: str) -> str:
    """Format an alert summary dictionary into a clean Markdown report."""
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Wazuh Alert Investigation Summary",
        "",
        f"- **Generated (UTC):** {generated}",
        f"- **Input Source:** `{source_name}`",
        f"- **Total Alerts Analyzed:** **{summary['total_alerts']}**",
        "",
        "## Severity Breakdown",
        "",
        "| Severity | Count |",
        "|---|---:|",
    ]
    if summary["severities"]:
        for sev, count in summary["severities"].items():
            lines.append(f"| `{sev}` | {count} |")
    else:
        lines.append("| *(none)* | 0 |")

    def _add_table(title: str, header: str, rows: list[tuple[str, int]]) -> None:
        lines.extend(["", f"## {title}", "", f"| {header} | Count |", "|---|---:|"])
        if rows:
            for item, count in rows:
                safe_item = item.replace("|", "\\|")
                lines.append(f"| `{safe_item}` | {count} |")
        else:
            lines.append("| *(none observed)* | 0 |")

    _add_table("Top Detection Rules", "Rule", summary["top_rules"])
    _add_table("Top Affected Endpoints", "Agent / Host", summary["top_agents"])
    _add_table("MITRE ATT&CK Techniques", "Technique ID", summary["mitre_techniques"])
    _add_table("Top Source IPs", "Source IP", summary["top_source_ips"])
    lines.append("")
    return "\n".join(lines)


def decode_powershell_base64(encoded: str) -> str:
    """Safely decode a PowerShell -EncodedCommand Base64 UTF-16LE string offline."""
    cleaned = "".join(encoded.split())
    if not cleaned:
        raise ValueError("Encoded string is empty.")
    # Pad Base64 if trailing '=' characters were stripped
    padding = (-len(cleaned)) % 4
    cleaned += "=" * padding
    try:
        raw_bytes = base64.b64decode(cleaned, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError(f"Invalid Base64 input: {exc}") from exc
    return raw_bytes.decode("utf-16-le", errors="replace")


def load_dotenv_file(env_path: Path) -> None:
    """Minimal .env loader (does not overwrite variables already set in shell)."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def check_api_status(env_file: Path | None = None) -> int:
    """Authenticate against the Wazuh Manager API using env vars and print basic status."""
    if env_file is not None:
        load_dotenv_file(env_file)
    else:
        load_dotenv_file(Path.cwd() / ".env")

    api_url = os.environ.get("WAZUH_API_URL", "").rstrip("/")
    api_user = os.environ.get("WAZUH_API_USER", "")
    api_password = os.environ.get("WAZUH_API_PASSWORD", "")
    verify_ssl = os.environ.get("WAZUH_VERIFY_SSL", "true").lower() in ("1", "true", "yes")

    if not api_url or not api_user or not api_password or api_password == "CHANGE_ME_LOCAL_ONLY":
        print(
            "ERROR: Missing local API credentials.\n"
            "Copy .env.example to .env and set WAZUH_API_URL, WAZUH_API_USER, and WAZUH_API_PASSWORD "
            "(never commit .env to Git).",
            file=sys.stderr,
        )
        return 2

    ctx = ssl.create_default_context()
    if not verify_ssl:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

    auth_bytes = f"{api_user}:{api_password}".encode("utf-8")
    auth_header = "Basic " + base64.b64encode(auth_bytes).decode("ascii")

    token_req = urllib.request.Request(
        f"{api_url}/security/user/authenticate?raw=true",
        method="POST",
        headers={"Authorization": auth_header},
    )
    try:
        with urllib.request.urlopen(token_req, context=ctx, timeout=10) as resp:
            jwt_token = resp.read().decode("utf-8").strip()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"ERROR: Could not authenticate with Wazuh API at {api_url}: {exc}", file=sys.stderr)
        return 1

    info_req = urllib.request.Request(
        f"{api_url}/",
        method="GET",
        headers={"Authorization": f"Bearer {jwt_token}"},
    )
    try:
        with urllib.request.urlopen(info_req, context=ctx, timeout=10) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: Authenticated, but failed to query API root: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(payload, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wazuh_investigator",
        description="Beginner-friendly SOC L1 toolkit for Wazuh alert triage & safe decoding.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_analyze = sub.add_parser(
        "analyze-file",
        help="Summarize a real exported Wazuh JSON or JSONL alert file.",
    )
    p_analyze.add_argument("input", type=Path, help="Path to exported .json or .jsonl alert file")
    p_analyze.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional path to save the Markdown summary report",
    )

    p_decode = sub.add_parser(
        "decode-ps",
        help="Safely decode a Base64 UTF-16LE PowerShell -EncodedCommand string offline.",
    )
    p_decode.add_argument("encoded", type=str, help="Base64 string from process.command_line")

    p_api = sub.add_parser(
        "api-status",
        help="Check connectivity to your local Wazuh Manager API using .env credentials.",
    )
    p_api.add_argument(
        "--env-file",
        type=Path,
        default=None,
        help="Optional path to local .env file (defaults to ./.env)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "analyze-file":
        if not args.input.is_file():
            print(f"ERROR: File not found: {args.input}", file=sys.stderr)
            return 2
        try:
            alerts = load_alerts_from_file(args.input)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        summary = summarize_alerts(alerts)
        report = render_markdown_report(summary, args.input.name)
        print(report)
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(report, encoding="utf-8")
            print(f"\nSaved report to: {args.output}")
        return 0

    if args.command == "decode-ps":
        try:
            decoded = decode_powershell_base64(args.encoded)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        print("=== Decoded PowerShell (UTF-16LE, OFFLINE — NOT EXECUTED) ===")
        print(decoded)
        return 0

    if args.command == "api-status":
        return check_api_status(args.env_file)

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
