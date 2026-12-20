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
        self.assertEqual(item["eta_seconds"], 42)

    def test_socket_vehicle_without_timestamp_is_rejected(self):
        self.assertIsNone(bmtc_live._bmtc2_vehicle({
            "_latitude": 12.9716, "_longitude": 77.5946, "vNo": "KA01AA1234",
        }, "328-H"))

    def test_current_provider_uses_socket_route_ids(self):
        raw = [{"_route_id": "route-a", "sId": "unknown", "_latitude": 12.9716, "_longitude": 77.5946, "bearing": 90,
                "vNo": "KA01AA1234", "tS": 1890000000000}]
        with patch.dict(os.environ, {"BMTC_LIVE_PROVIDER": "bmtc2"}), \
             patch.object(bmtc_live, "_bmtc2_route_ids", return_value=[("route-a", "328-H")]), \
             patch.object(bmtc_live, "_bmtc2_socket_snapshot", return_value=raw), \
             patch.object(bmtc_live, "_bmtc2_route_branches", return_value=[{
                 "route_id": "route-a", "direction": "towards destination", "stations": [],
                 "by_id": {}, "map_data": [],
             }]), \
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

    def test_ordered_stop_sequence_classifies_approaching_and_opposite_buses(self):
        def branch(route_id, direction, names):
            stations = [{
                "index": i, "id": f"{route_id}-stop-{i}", "name": name,
                "lat": 12.90 + i * 0.01, "lon": 77.50 + i * 0.01,
                "group": {"vehicleDetails": []},
            } for i, name in enumerate(names)]
            return {"route_id": route_id, "direction": direction, "stations": stations,
                    "by_id": {s["id"]: s["index"] for s in stations}, "map_data": []}

        raw = [
            {"_route_id": "out", "sId": "out-stop-0", "_latitude": 12.90, "_longitude": 77.50,
             "vNo": "KA01OUT", "tS": 1890000000000},
            {"_route_id": "back", "sId": "back-stop-2", "_latitude": 12.92, "_longitude": 77.52,
             "vNo": "KA01BACK", "tS": 1890000000000},
            {"_route_id": "out", "sId": "out-stop-2", "_latitude": 12.92, "_longitude": 77.52,
             "vNo": "KA01PAST", "tS": 1890000000000},
        ]
        branches = [branch("out", "towards Destination", ["Origin", "Board", "Destination"]),
                    branch("back", "towards Origin", ["Destination", "Board", "Origin"])]
        with patch.dict(os.environ, {"BMTC_LIVE_PROVIDER": "bmtc2"}), \
             patch.object(bmtc_live, "_bmtc2_route_ids", return_value=[("out", "328-H"), ("back", "328-H")]), \
             patch.object(bmtc_live, "_bmtc2_socket_snapshot", return_value=raw), \
             patch.object(bmtc_live, "_bmtc2_route_branches", return_value=branches), \
             patch.object(bmtc_live, "_cached_route", return_value=None):
            result = bmtc_live.live_route("328-H", 12.91, 77.51, alight_lat=12.92, alight_lon=77.52,
                                          stop_name="Board", alight_name="Destination", force_refresh=True)
        self.assertTrue(result["direction"]["verified"])
        self.assertEqual(result["direction"]["branch"], "towards Destination")
        self.assertEqual(result["vehicles"][0]["relevance"], "approaching")
        # Passed and opposite-direction buses must not be drawn: only the approaching bus is in vehicles.
        self.assertEqual([bus["label"] for bus in result["vehicles"]], ["KA01OUT"])
        self.assertEqual(sorted(bus["relevance"] for bus in result["hidden"]), ["passed", "wrong_direction"])
        self.assertEqual(result["counts"]["reported"], 3)


if __name__ == "__main__":
    unittest.main()
