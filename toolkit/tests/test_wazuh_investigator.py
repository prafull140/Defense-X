"""Unit tests for toolkit/wazuh_investigator.py.

IMPORTANT:
These tests use small, ephemeral synthetic data created purely in memory or
temporary directories to verify parser logic. They are NOT real lab alerts
and are never stored as evidence or results.
"""

from __future__ import annotations

import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLKIT_DIR = Path(__file__).resolve().parents[1]
if str(TOOLKIT_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLKIT_DIR))

import wazuh_investigator as wi  # noqa: E402


class TestWazuhInvestigator(unittest.TestCase):
    def test_decode_powershell_base64_roundtrip(self) -> None:
        original = 'Write-Output "SOC Unit Test"'
        encoded = base64.b64encode(original.encode("utf-16-le")).decode("ascii")
        self.assertEqual(wi.decode_powershell_base64(encoded), original)

    def test_decode_powershell_base64_invalid(self) -> None:
        with self.assertRaises(ValueError):
            wi.decode_powershell_base64("!!!not-base64!!!")

    def test_normalize_severity_wcs_and_legacy(self) -> None:
        self.assertEqual(wi.normalize_severity({"event": {"severity": "High"}}), "high")
        self.assertEqual(wi.normalize_severity({"log": {"level": "informational"}}), "info")
        self.assertEqual(wi.normalize_severity({"rule": {"level": 13}}), "critical")
        self.assertEqual(wi.normalize_severity({"rule": {"level": 6}}), "medium")
        self.assertEqual(wi.normalize_severity({}), "unknown")

    def test_extract_mitre_ids(self) -> None:
        alert = {
            "tags": ["attack.execution", "attack.t1059.001", "custom.tag"],
            "threat": {"technique": {"id": ["T1027"]}},
        }
        self.assertEqual(wi.extract_mitre_ids(alert), ["T1027", "T1059.001"])

    def test_load_opensearch_hits_and_summarize(self) -> None:
        unit_payload = {
            "hits": {
                "hits": [
                    {
                        "_source": {
                            "rule": {"name": "Unit Test Rule A"},
                            "event": {"severity": "high"},
                            "agent": {"name": "unit-ep-01"},
                            "source": {"ip": "192.0.2.10"},
                            "tags": ["attack.t1110.001"],
                        }
                    },
                    {
                        "_source": {
                            "rule": {"name": "Unit Test Rule A"},
                            "event": {"severity": "medium"},
                            "agent": {"name": "unit-ep-02"},
                            "source": {"ip": "192.0.2.10"},
                            "tags": ["attack.t1110.001"],
                        }
                    },
                ]
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "unit_hits.json"
            fp.write_text(json.dumps(unit_payload), encoding="utf-8")
            alerts = wi.load_alerts_from_file(fp)
            summary = wi.summarize_alerts(alerts)
            md = wi.render_markdown_report(summary, fp.name)

        self.assertEqual(summary["total_alerts"], 2)
        self.assertEqual(summary["severities"], {"high": 1, "medium": 1})
        self.assertEqual(summary["top_rules"], [("Unit Test Rule A", 2)])
        self.assertEqual(summary["mitre_techniques"], [("T1110.001", 2)])
        self.assertIn("Unit Test Rule A", md)

    def test_load_jsonl_and_empty_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            empty_fp = Path(tmp) / "empty.jsonl"
            empty_fp.write_text("", encoding="utf-8")
            self.assertEqual(wi.load_alerts_from_file(empty_fp), [])

            jsonl_fp = Path(tmp) / "unit.jsonl"
            lines = [
                json.dumps({"rule": {"description": "Legacy rule", "level": 9}, "agent": {"name": "lin-01"}}),
                json.dumps({"rule": {"description": "Legacy rule", "level": 3}, "agent": {"name": "lin-01"}}),
            ]
            jsonl_fp.write_text("\n".join(lines), encoding="utf-8")
            alerts = wi.load_alerts_from_file(jsonl_fp)
            self.assertEqual(len(alerts), 2)
            self.assertEqual(wi.normalize_severity(alerts[0]), "high")
            self.assertEqual(wi.normalize_severity(alerts[1]), "low")

    def test_api_status_rejects_placeholder_password(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_fp = Path(tmp) / ".env"
            env_fp.write_text(
                "WAZUH_API_URL=https://192.0.2.1:55000\n"
                "WAZUH_API_USER=wazuh-wui\n"
                "WAZUH_API_PASSWORD=CHANGE_ME_LOCAL_ONLY\n",
                encoding="utf-8",
            )
            rc = wi.check_api_status(env_fp)
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
