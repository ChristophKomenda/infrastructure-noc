import unittest

from custom_components.infrastructure_noc.engine import (
    discover,
    dashboard,
)


class WANDashboardTests(unittest.TestCase):

    def fixture(self):
        metrics = [
            ("primary", "WAN Quality", "primary_quality_score"),
            ("primary", "WAN Quality", "primary_http_time"),
            ("primary", "WAN History", "sla_compliance"),
            ("secondary", "WAN History", "sla_compliance"),
            ("primary", "WAN Provider Health", "freshness"),
            ("primary", "Network Resilience", "active_interface"),
        ]

        states = []
        entities = []
        devices = {}

        for node, device, metric in metrics:
            key = device.lower().replace(" ", "_")

            entity = f"sensor.{node}_{key}_{metric}"
            identity = f"{node}_{key}"

            states.append({
                "entity_id": entity,
                "attributes": {},
            })

            entities.append({
                "entity_id": entity,
                "device_id": identity,
                "platform": "mqtt",
            })

            devices[identity] = {
                "id": identity,
                "name": f"{node} {device}",
            }

        return states, entities, list(devices.values()), []

    def wan_view(self, items):
        return next(
            view for view in dashboard(items)["views"]
            if view["path"] == "wan-resilience"
        )

    def test_discovery(self):
        items = discover(*self.fixture())

        self.assertEqual(len(items), 6)

        self.assertTrue(all(
            i["wan_resilience"] for i in items
        ))

    def test_network_classification(self):
        items = discover(*self.fixture())

        self.assertTrue(all(
            i["section"] == "Network" for i in items
        ))

    def test_view(self):
        items = discover(*self.fixture())

        self.assertEqual(
            self.wan_view(items)["title"],
            "WAN Resilience",
        )

    def test_multi_node(self):
        items = discover(*self.fixture())
        view = self.wan_view(items)

        titles = [
            c.get("title", "") for c in view["cards"]
        ]

        self.assertTrue(any("primary" in t for t in titles))
        self.assertTrue(any("secondary" in t for t in titles))

    def test_empty(self):
        self.assertEqual(
            [v["title"] for v in dashboard([])["views"]],
            ["Overview", "Incidents"],
        )

    def test_generic_sensor(self):
        items = discover(
            [{"entity_id": "binary_sensor.wan_online"}],
            [], [], [],
        )

        self.assertFalse(items[0]["wan_resilience"])

        self.assertNotIn(
            "wan-resilience",
            [v["path"] for v in dashboard(items)["views"]],
        )

    def test_navigation(self):
        result = dashboard(
            discover(*self.fixture()),
            "test-noc",
        )

        self.assertTrue(any(
            c.get("tap_action", {}).get("navigation_path")
            == "/test-noc/wan-resilience"
            for c in result["views"][0]["cards"]
        ))

    def test_disabled_entity(self):
        states, entities, devices, areas = self.fixture()

        entities[0]["disabled_by"] = "user"

        self.assertEqual(
            len(discover(states, entities, devices, areas)),
            5,
        )

    def test_hidden_entity(self):
        states, entities, devices, areas = self.fixture()

        entities[0]["hidden_by"] = "user"

        self.assertEqual(
            len(discover(states, entities, devices, areas)),
            5,
        )

    def test_no_duplicate_entities(self):
        items = discover(*self.fixture())

        view = self.wan_view(items + items)

        ids = [
            entity
            for card in view["cards"]
            for entity in card.get("entities", [])
        ]

        self.assertEqual(len(ids), len(set(ids)))

    def test_unknown_backup_no_false_incident(self):
        states = [{
            "entity_id": "sensor.pi_wan_quality_backup_quality_score",
            "state": "unknown",
        }]

        items = discover(states, [], [], [])

        self.assertTrue(items[0]["wan_resilience"])

        incidents = next(
            v for v in dashboard(items)["views"]
            if v["path"] == "incidents"
        )

        self.assertEqual(len(incidents["cards"]), 1)

    def test_filtered_items_no_wan_view(self):
        items = discover(*self.fixture())

        filtered = [
            i for i in items
            if i["section"] != "Network"
        ]

        self.assertNotIn(
            "wan-resilience",
            [v["path"] for v in dashboard(filtered)["views"]],
        )


if __name__ == "__main__":
    unittest.main()
