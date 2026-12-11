import json
import unittest

from custom_components.infrastructure_noc.security import (
    identify_firewall,
    firewall_incident_entries,
    RAW_FIELDS,
)

from custom_components.infrastructure_noc.intelligence import (
    identify_intelligence,
    intelligence_groups,
)

from custom_components.infrastructure_noc.engine import (
    discover,
    dashboard,
)

from custom_components.infrastructure_noc.filters import (
    validate_config,
    filter_items,
)

A = "a" * 20
B = "b" * 20


def entity(host, field):
    return {
        "entity_id": f"sensor.host_{host}_{field}",
        "unique_id": f"lfm_{host}_{field}",
        "platform": "mqtt",
    }


def item(host, field):
    ent = entity(host, field)

    return {
        "entity_id": ent["entity_id"],
        "intelligence": identify_intelligence(ent),
    }


class SecurityTests(unittest.TestCase):

    def test_all_raw_fields(self):
        for field in RAW_FIELDS:
            with self.subTest(field=field):
                self.assertEqual(
                    identify_firewall(entity(A, field))["field"],
                    field,
                )

    def test_renamed(self):
        ent = entity(A, "firewall_active")
        ent["entity_id"] = "sensor.custom_renamed"

        self.assertEqual(
            identify_firewall(ent)["source_id"], A
        )

    def test_summary(self):
        ent = {
            "entity_id": "sensor.summary",
            "unique_id": A + "_security_summary",
            "platform": "linux_firewall_monitor",
        }

        self.assertEqual(
            identify_firewall(ent)["field"],
            "security_summary",
        )

    def test_wrong_platform(self):
        ent = entity(A, "firewall_active")
        ent["platform"] = "template"

        self.assertIsNone(identify_firewall(ent))

    def test_wrong_domain(self):
        ent = entity(A, "firewall_active")
        ent["entity_id"] = "switch.firewall"

        self.assertIsNone(identify_firewall(ent))

    def test_unknown_field(self):
        self.assertIsNone(
            identify_firewall(entity(A, "unexpected"))
        )

    def test_invalid_identity(self):
        self.assertIsNone(
            identify_firewall(entity("bad", "firewall_active"))
        )

    def test_hidden(self):
        ent = entity(A, "firewall_active")
        ent["hidden_by"] = "user"

        self.assertIsNone(identify_firewall(ent))

    def test_disabled(self):
        ent = entity(A, "firewall_active")
        ent["disabled_by"] = "user"

        self.assertIsNone(identify_firewall(ent))

    def test_multi_host(self):
        groups = intelligence_groups([
            item(A, "firewall_active"),
            item(B, "firewall_active"),
        ])

        self.assertEqual(len(groups), 2)

    def test_ambiguity(self):
        first = item(A, "firewall_active")
        second = dict(first, entity_id="sensor.duplicate")

        group = intelligence_groups([first, second])[0]

        self.assertNotIn(
            "firewall_active", group["entities"]
        )

        self.assertIn(
            "firewall_active", group["ambiguous_fields"]
        )

    def test_optional_summary(self):
        group = intelligence_groups([
            item(A, "firewall_active")
        ])[0]

        self.assertNotIn(
            "security_summary", group["missing_fields"]
        )

    def test_missing_collection_status(self):
        group = intelligence_groups([
            item(A, "firewall_active")
        ])[0]

        self.assertEqual(firewall_incident_entries(group), [])

    def test_priorities(self):
        group = intelligence_groups([
            item(A, "collection_complete"),
            item(A, "configuration_drift"),
            item(A, "docker_review_required"),
        ])[0]

        priorities = sorted(
            priority
            for priority, _ in firewall_incident_entries(group)
        )

        self.assertEqual(priorities, [2, 3, 4])

    def test_summary_preference(self):
        group = intelligence_groups([
            item(A, "collection_complete"),
            item(A, "configuration_drift"),
            {
                "entity_id": "sensor.summary",
                "intelligence": {
                    "provider": "linux-firewall-monitor",
                    "source_id": A,
                    "field": "security_summary",
                },
            },
        ])[0]

        self.assertEqual(
            sorted(
                p for p, _ in firewall_incident_entries(group)
            ),
            [2, 3],
        )

    def test_security_dashboard(self):
        entities = [
            entity(A, "firewall_active"),
            entity(A, "collection_complete"),
            entity(B, "firewall_active"),
        ]

        states = [
            {
                "entity_id": ent["entity_id"],
                "state": "True",
                "attributes": {},
            }
            for ent in entities
        ]

        items = discover(states, entities, [], [])

        self.assertEqual(len(items), 3)

        self.assertTrue(
            all(i["section"] == "Security" for i in items)
        )

        config = dashboard(items)
        paths = {v["path"] for v in config["views"]}

        self.assertIn("security", paths)
        self.assertIn("intelligence", paths)
        self.assertIn("incidents", paths)

        json.dumps(config)

    def test_no_provider_no_security_view(self):
        paths = {
            v["path"] for v in dashboard([])["views"]
        }

        self.assertNotIn("security", paths)

    def test_security_filter(self):
        config = validate_config({
            "include_sections": ["Security"]
        })

        items = [
            {
                "entity_id": "sensor.firewall",
                "section": "Security",
            },
            {
                "entity_id": "sensor.cpu",
                "section": "Server",
            },
        ]

        self.assertEqual(
            len(filter_items(items, config)), 1
        )


if __name__ == "__main__":
    unittest.main()
