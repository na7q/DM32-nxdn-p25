# SPDX-License-Identifier: GPL-3.0-or-later
import io
import json
import unittest
from tools.capture_rx import record


class Link:
    def version(self):
        return {"board": "DM-32UV", "git": "cafe", "serial": "private"}

    def diag(self):
        return 10, ["flash 852018 cal factory iqinv 0 rf B", "DMR on+cb tk8", "C3 D2 crc7 u1/0", "private diagnostic"]

    def view(self, sections):
        assert "dmr_stats" in sections
        return {"ms": 25, "call.rx_calls": 2, "call.src_name": "private", "call.gps_lat": "private"}


class CaptureTest(unittest.TestCase):
    def test_rf_revision_and_selected_counters_only(self):
        stream = io.StringIO()
        delays = []
        record(Link(), "dmr", 2, stream, delays.append)
        head, first, second = map(json.loads, stream.getvalue().splitlines())
        self.assertEqual(head["device"], {"board": "DM-32UV", "git": "cafe", "rf_setup": "B", "rx_iq_inverted": 0})
        self.assertEqual(first, {"ms": 25, "call.rx_calls": 2, "modem": {
            "ticks": 8, "csbk": 3, "data": 2, "crc_errors": 7, "unusable": 1, "unlocked": 0}})
        self.assertEqual(first, second)
        self.assertEqual(delays, [1])

    def test_tier3_filters_station_identity_and_payloads(self):
        class Tier3Link(Link):
            def view(self, sections):
                assert "t3" in sections and "t3_roam" in sections
                return {"t3.header_hw_ok": "1", "t3.header_cc": "11", "t3.header_syndrome": "42405", "t3.state": "hunt", "t3.csbk": "0", "t3.own_id": "private",
                        "t3.last_tx": "private", "t3.crc_bad": "9"}

        out = io.StringIO()
        record(Tier3Link(), "t3", 1, out)
        sample = json.loads(out.getvalue().splitlines()[1])
        self.assertEqual(sample["t3.crc_bad"], "9")
        self.assertEqual(sample["t3.header_syndrome"], "42405")
        self.assertNotIn("private", out.getvalue())
