import unittest

from custom_components.infrastructure_noc import engine

from custom_components.infrastructure_noc.intelligence import (
    CORRELATION_FIELDS,
    POWERLINE_FIELDS,
    POWERLINE_BINARY,
    identify_intelligence,
    intelligence_groups,
)


def entry(uid, eid, **kwargs):
    return {
        "unique_id": uid,
        "entity_id": eid,
        "platform": "mqtt",
        **kwargs,
    }


def powerline(field, node="pi5", name=None):
    domain = (
        "binary_sensor"
        if field in POWERLINE_BINARY
        else "sensor"
    )

    return entry(
        f"powerline2mqtt_{node}_intelligence_{field}",
        f"{domain}.{name or field}",
    )


def correlation(field):
    return entry(
        f"infra_correlation_{field}",
        f"sensor.custom_{field}",
    )


def item(entity):
    return {
        "entity_id": entity["entity_id"],
        "intelligence": identify_intelligence(entity),
    }


class IntelligenceTests(unittest.TestCase):

    def test_all_powerline_fields(self):
        for field in POWERLINE_FIELDS:
            with self.subTest(field=field):
                identity = identify_intelligence(
                    powerline(field)
                )

                self.assertEqual(identity, {
                    "provider": "powerline2mqtt",
                    "source_id": "pi5",
                    "field": field,
                })

    def test_all_correlation_fields(self):
        for field in CORRELATION_FIELDS:
            with self.subTest(field=field):
                identity = identify_intelligence(
                    correlation(field)
                )

                self.assertEqual(
                    identity["provider"],
                    "infrastructure-ha-monitor",
                )

                self.assertEqual(
                    identity["source_id"],
                    "correlation",
                )

                self.assertEqual(
                    identity["field"], field
                )

    def test_renamed_entity(self):
        entity = powerline(
            "network_health",
            name="my_custom_health",
        )

        self.assertEqual(
            identify_intelligence(entity)["field"],
            "network_health",
        )

    def test_disabled_entity(self):
        entity = powerline("network_health")
        entity["disabled_by"] = "user"

        self.assertIsNone(
            identify_intelligence(entity)
        )

    def test_hidden_entity(self):
        entity = powerline("network_health")
        entity["hidden_by"] = "user"

        self.assertIsNone(
            identify_intelligence(entity)
        )

    def test_wrong_platform(self):
        entity = powerline("network_health")
        entity["platform"] = "template"

        self.assertIsNone(
            identify_intelligence(entity)
        )

    def test_wrong_sensor_domain(self):
        entity = powerline("network_problem")
        entity["entity_id"] = "sensor.problem"

        self.assertIsNone(
            identify_intelligence(entity)
        )

    def test_unknown_powerline_field(self):
        self.assertIsNone(
            identify_intelligence(
                powerline("unsupported_metric")
            )
        )

    def test_unknown_correlation_field(self):
        self.assertIsNone(
            identify_intelligence(
                correlation("unsupported_metric")
            )
        )

    def test_regular_powerline_adapter(self):
        self.assertIsNone(
            identify_intelligence(entry(
                "powerline2mqtt_pi5_adapter_tx",
                "sensor.adapter_tx",
            ))
        )

    def test_unrelated_entity(self):
        self.assertIsNone(
            identify_intelligence(entry(
                "other_network_health",
                "sensor.network_health",
            ))
        )

    def test_missing_unique_id(self):
        entity = powerline("network_health")
        entity.pop("unique_id")

        self.assertIsNone(
            identify_intelligence(entity)
        )

    def test_invalid_input(self):
        for value in (None, [], "bad", 10):
            with self.subTest(value=value):
                self.assertIsNone(
                    identify_intelligence(value)
                )

    def test_invalid_unique_id_type(self):
        entity = powerline("network_health")
        entity["unique_id"] = 123

        self.assertIsNone(
            identify_intelligence(entity)
        )

    def test_multiple_powerline_collectors(self):
        items = [
            item(powerline(
                "network_health",
                node="pi5",
                name="pi5_health",
            )),
            item(powerline(
                "network_health",
                node="pi_2",
                name="pi2_health",
            )),
        ]

        groups = intelligence_groups(items)

        self.assertEqual(len(groups), 2)

        self.assertEqual(
            {g["source_id"] for g in groups},
            {"pi5", "pi_2"},
        )

    def test_complete_powerline_group(self):
        groups = intelligence_groups([
            item(powerline(field))
            for field in POWERLINE_FIELDS
        ])

        self.assertEqual(len(groups), 1)
        self.assertEqual(
            len(groups[0]["entities"]), 8
        )
        self.assertEqual(
            groups[0]["missing_fields"], []
        )

    def test_partial_group(self):
        groups = intelligence_groups([
            item(powerline("network_health"))
        ])

        self.assertEqual(
            len(groups[0]["missing_fields"]), 7
        )

    def test_ambiguous_identity(self):
        groups = intelligence_groups([
            item(powerline(
                "network_health", name="first"
            )),
            item(powerline(
                "network_health", name="second"
            )),
        ])

        self.assertEqual(
            groups[0]["ambiguous_fields"],
            ["network_health"],
        )

        self.assertNotIn(
            "network_health",
            groups[0]["entities"],
        )

    def test_identical_input_deduplicated(self):
        value = item(powerline("network_health"))

        groups = intelligence_groups([
            value, value
        ])

        self.assertEqual(
            len(groups[0]["entities"]), 1
        )

        self.assertEqual(
            groups[0]["ambiguous_fields"], []
        )

    def test_empty_groups(self):
        self.assertEqual(
            intelligence_groups([]), []
        )

    def test_normal_entities_ignored(self):
        self.assertEqual(
            intelligence_groups([
                {"entity_id": "sensor.temperature"}
            ]),
            [],
        )

    def test_discovery_preserves_renamed_powerline(self):
        entity = powerline(
            "network_health",
            name="custom_label",
        )

        state = {
            "entity_id": entity["entity_id"],
            "state": "learning",
            "attributes": {},
        }

        items = engine.discover(
            [state], [entity], [], []
        )

        self.assertEqual(len(items), 1)
        self.assertEqual(
            items[0]["section"], "Network"
        )
        self.assertEqual(
            items[0]["intelligence"]["field"],
            "network_health",
        )

    def test_discovery_preserves_correlation(self):
        entity = correlation("status")

        state = {
            "entity_id": entity["entity_id"],
            "state": "healthy",
            "attributes": {},
        }

        items = engine.discover(
            [state], [entity], [], []
        )

        self.assertEqual(len(items), 1)
        self.assertEqual(
            items[0]["section"], "Server"
        )

    def test_unknown_state_remains_discoverable(self):
        entity = powerline("network_health")

        state = {
            "entity_id": entity["entity_id"],
            "state": "unknown",
            "attributes": {},
        }

        items = engine.discover(
            [state], [entity], [], []
        )

        self.assertEqual(len(items), 1)

    def test_unavailable_state_remains_discoverable(self):
        entity = powerline("network_problem")

        state = {
            "entity_id": entity["entity_id"],
            "state": "unavailable",
            "attributes": {},
        }

        items = engine.discover(
            [state], [entity], [], []
        )

        self.assertEqual(len(items), 1)

    def test_group_order_is_deterministic(self):
        items = [
            item(powerline("network_health")),
            item(correlation("status")),
            item(powerline("recommended_action")),
        ]

        self.assertEqual(
            intelligence_groups(items),
            intelligence_groups(reversed(items)),
        )

    def test_invalid_provider_ignored(self):
        self.assertEqual(
            intelligence_groups([{
                "entity_id": "sensor.fake",
                "intelligence": {
                    "provider": "fake",
                    "source_id": "x",
                    "field": "status",
                },
            }]),
            [],
        )

    def test_learning_not_reclassified(self):
        entity = powerline("network_health")

        state = {
            "entity_id": entity["entity_id"],
            "state": "learning",
            "attributes": {},
        }

        items = engine.discover(
            [state], [entity], [], []
        )

        self.assertFalse(items[0]["problem_on"])
        self.assertFalse(items[0]["connection_off"])


if __name__ == "__main__":
    unittest.main()
