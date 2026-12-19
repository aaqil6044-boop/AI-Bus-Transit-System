"""Contract tests for the current Namma BMTC 2.0 live socket adapter."""
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("RELIABILITY", "off")

from transit import bmtc_live


class BMTC2LiveTests(unittest.TestCase):
    def test_socket_payload_parser_handles_engine_io_framing(self):
        self.assertEqual(bmtc_live._bmtc2_payload_packets(b"2:40"), ["40"])
        body = b'16:42["message",{}]'
        self.assertEqual(bmtc_live._bmtc2_payload_packets(body), ['42["message",{}]'])

    def test_socket_vehicle_is_fresh_and_has_coordinates(self):
        item = bmtc_live._bmtc2_vehicle({
            "_latitude": 12.9716, "_longitude": 77.5946, "bearing": 90,
            "vNo": "KA01AA1234", "tS": 1890000000000, "eta": 42,
        }, "328-H")
        self.assertEqual(item["label"], "KA01AA1234")
        self.assertEqual(item["route"], "328-H")
        self.assertEqual(item["freshness"], "fresh")
        self.assertEqual(item["eta"], "42")

    def test_socket_vehicle_without_timestamp_is_rejected(self):
        self.assertIsNone(bmtc_live._bmtc2_vehicle({
            "_latitude": 12.9716, "_longitude": 77.5946, "vNo": "KA01AA1234",
        }, "328-H"))

    def test_current_provider_uses_socket_route_ids(self):
        raw = [{"_latitude": 12.9716, "_longitude": 77.5946, "bearing": 90,
                "vNo": "KA01AA1234", "tS": 1890000000000}]
        with patch.dict(os.environ, {"BMTC_LIVE_PROVIDER": "bmtc2"}), \
             patch.object(bmtc_live, "_bmtc2_route_ids", return_value=[("route-a", "328-H")]), \
             patch.object(bmtc_live, "_bmtc2_socket_snapshot", return_value=raw), \
             patch.object(bmtc_live, "_cached_route", return_value=None):
            result = bmtc_live.live_route("328-H", force_refresh=True)
        self.assertEqual(result["provider"], "bmtc2-socket")
        self.assertEqual(result["route_ids"], ["route-a"])
        self.assertEqual([bus["label"] for bus in result["vehicles"]], ["KA01AA1234"])

    def test_current_provider_falls_back_only_when_feed_is_unavailable(self):
        legacy = {"available": True, "route": "328-H", "vehicles": []}
        with patch.dict(os.environ, {"BMTC_LIVE_PROVIDER": "bmtc2"}), \
             patch.object(bmtc_live, "_bmtc2_live_route", side_effect=bmtc_live.BMTC2Unavailable("offline")), \
             patch.object(bmtc_live, "_legacy_live_route", return_value=legacy) as fallback:
            result = bmtc_live.live_route("328-H")
        fallback.assert_called_once()
        self.assertIs(result, legacy)


if __name__ == "__main__":
    unittest.main()
