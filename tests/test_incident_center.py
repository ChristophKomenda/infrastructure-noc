import json
import unittest

from custom_components.infrastructure_noc import engine

from custom_components.infrastructure_noc.intelligence import (
    POWERLINE_FIELDS,
    POWERLINE_BINARY,
    CORRELATION_FIELDS,
)

from custom_components.infrastructure_noc.incident_center import (
    prioritized_entries,
    prioritized_incident_cards,
    covered_powerline_problem_entities,
)


def item(provider, field, node="pi5"):

    powerline = provider == "powerline2mqtt"

    domain = (
        "binary_sensor"
        if powerline and field in POWERLINE_BINARY
        else "sensor"
    )

    eid = f"{domain}.{node}_{field}"

    return {
        "entity_id": eid,
        "section": "Network" if powerline else "Server",
        "device": provider,
        "device_id": node,
        "area": "Test",
        "wan_resilience": False,
        "problem_on": field == "network_problem",
        "connection_off": False,
        "http": False,
        "intelligence": {
            "provider": provider,
            "source_id": node if powerline else "correlation",
            "field": field,
        },
    }


def powerline_items(node="pi5"):

    return [
        item("powerline2mqtt", field, node)
        for field in sorted(POWERLINE_FIELDS)
    ]


def correlation_items():

    return [
        item("infrastructure-ha-monitor", field, "infra")
        for field in sorted(CORRELATION_FIELDS)
    ]


def matches(condition, states):
    """Evaluate the supported conditional-card subset."""

    kind = condition["condition"]

    if kind == "or":

        return any(
            matches(value, states)
            for value in condition["conditions"]
        )

    if kind == "and":

        return all(
            matches(value, states)
            for value in condition["conditions"]
        )

    if kind != "state":
        raise AssertionError(kind)

    actual = states.get(
        condition["entity"], "unknown"
    )

    if "state_not" in condition:
        return actual != condition["state_not"]

    return actual == condition["state"]


def visible_priorities(items, states):

    return [
        priority
        for priority, card in prioritized_entries(items)
        if all(
            matches(condition, states)
            for condition in card["conditions"]
        )
    ]


def powerline_states(health, fresh="on"):

    return {
        "sensor.pi5_network_health": health,
        "binary_sensor.pi5_diagnostics_fresh": fresh,
    }


class IncidentCenterTests(unittest.TestCase):

    def test_empty_items(self):

        self.assertEqual(
            prioritized_incident_cards([]), []
        )

    def test_correlation_critical(self):

        self.assertEqual(
            visible_priorities(
                correlation_items(),
                {"sensor.infra_status": "critical"},
            ),
            [1],
        )

    def test_correlation_degraded(self):

        self.assertEqual(
            visible_priorities(
                correlation_items(),
                {"sensor.infra_status": "degraded"},
            ),
            [2],
        )

    def test_correlation_healthy(self):

        self.assertEqual(
            visible_priorities(
                correlation_items(),
                {"sensor.infra_status": "healthy"},
            ),
            [],
        )

    def test_correlation_unknown(self):

        self.assertEqual(
            visible_priorities(
                correlation_items(),
                {"sensor.infra_status": "unknown"},
            ),
            [3],
        )

    def test_correlation_unavailable(self):

        self.assertEqual(
            visible_priorities(
                correlation_items(),
                {"sensor.infra_status": "unavailable"},
            ),
            [3],
        )

    def test_powerline_healthy(self):

        self.assertEqual(
            visible_priorities(
                powerline_items(),
                powerline_states("healthy"),
            ),
            [],
        )

    def test_powerline_learning_is_information(self):

        self.assertEqual(
            visible_priorities(
                powerline_items(),
                powerline_states("learning"),
            ),
            [4],
        )

    def test_powerline_confirmed_problems(self):

        for state in (
            "degraded", "flapping",
            "missing", "combined_instability",
        ):

            with self.subTest(state=state):

                self.assertEqual(
                    visible_priorities(
                        powerline_items(),
                        powerline_states(state),
                    ),
                    [2],
                )

    def test_powerline_suspected_problems(self):

        for state in (
            "suspected_missing",
            "suspected_degradation",
        ):

            with self.subTest(state=state):

                self.assertEqual(
                    visible_priorities(
                        powerline_items(),
                        powerline_states(state),
                    ),
                    [2],
                )

    def test_stale_health_not_reported_as_problem(self):

        self.assertEqual(
            visible_priorities(
                powerline_items(),
                powerline_states("degraded", "off"),
            ),
            [3],
        )

    def test_stale_learning_not_reported_as_learning(self):

        self.assertEqual(
            visible_priorities(
                powerline_items(),
                powerline_states("learning", "off"),
            ),
            [3],
        )

    def test_unavailable_freshness(self):

        self.assertEqual(
            visible_priorities(
                powerline_items(),
                powerline_states(
                    "healthy", "unavailable"
                ),
            ),
            [3],
        )

    def test_unknown_freshness(self):

        self.assertEqual(
            visible_priorities(
                powerline_items(),
                powerline_states("healthy", "unknown"),
            ),
            [3],
        )

    def test_unknown_health(self):

        self.assertEqual(
            visible_priorities(
                powerline_items(),
                powerline_states("unknown"),
            ),
            [3],
        )

    def test_unavailable_health(self):

        self.assertEqual(
            visible_priorities(
                powerline_items(),
                powerline_states("unavailable"),
            ),
            [3],
        )

    def test_missing_freshness_identity(self):

        items = [
            value for value in powerline_items()
            if value["intelligence"]["field"]
                != "diagnostics_fresh"
        ]

        self.assertEqual(
            prioritized_entries(items), []
        )

    def test_missing_correlation_status(self):

        items = [
            value for value in correlation_items()
            if value["intelligence"]["field"] != "status"
        ]

        self.assertEqual(
            prioritized_entries(items), []
        )

    def test_priority_order(self):

        items = powerline_items() + correlation_items()

        entries = prioritized_entries(items)

        priorities = [
            priority for priority, _ in entries
        ]

        self.assertEqual(
            priorities, sorted(priorities)
        )

    def test_live_state_transition(self):

        items = powerline_items()

        states = powerline_states("learning")

        self.assertEqual(
            visible_priorities(items, states), [4]
        )

        states["sensor.pi5_network_health"] = "healthy"

        self.assertEqual(
            visible_priorities(items, states), []
        )

        states["sensor.pi5_network_health"] = "degraded"

        self.assertEqual(
            visible_priorities(items, states), [2]
        )

    def test_generic_problem_duplicate_removed(self):

        items = powerline_items()

        self.assertEqual(
            covered_powerline_problem_entities(items),
            {"binary_sensor.pi5_network_problem"},
        )

        self.assertEqual(
            engine.incident_cards(items), []
        )

    def test_generic_problem_fallback_retained(self):

        items = [
            item("powerline2mqtt", "network_problem")
        ]

        self.assertEqual(
            len(engine.incident_cards(items)), 1
        )

    def test_generic_http_indicator_retained(self):

        items = powerline_items() + [{
            "entity_id": "sensor.http_status",
            "problem_on": False,
            "connection_off": False,
            "http": True,
        }]

        self.assertEqual(
            len(engine.incident_cards(items)), 1
        )

    def test_generic_connectivity_retained(self):

        items = [{
            "entity_id": "binary_sensor.online",
            "problem_on": False,
            "connection_off": True,
            "http": False,
        }]

        self.assertEqual(
            len(engine.incident_cards(items)), 1
        )

    def test_multiple_collectors_independent(self):

        items = (
            powerline_items("pi5")
            + powerline_items("pi2")
        )

        entries = prioritized_entries(items)

        self.assertEqual(len(entries), 8)

    def test_static_values_not_embedded(self):

        items = powerline_items()

        first = prioritized_incident_cards(items)

        for value in items:
            value["state"] = "critical"

        self.assertEqual(
            first, prioritized_incident_cards(items)
        )

    def test_serialization(self):

        result = prioritized_incident_cards(
            powerline_items() + correlation_items()
        )

        self.assertEqual(
            json.loads(json.dumps(result)), result
        )

    def test_incident_view_integration(self):

        result = engine.dashboard(
            powerline_items() + correlation_items()
        )

        view = next(
            v for v in result["views"]
            if v["path"] == "incidents"
        )

        self.assertIn(
            "Prioritized diagnostics",
            json.dumps(view),
        )

    def test_recommendation_entity_referenced(self):

        result = prioritized_incident_cards(
            powerline_items()
        )

        self.assertIn(
            "sensor.pi5_recommended_action",
            json.dumps(result),
        )

    def test_no_automatic_remediation(self):

        result = json.dumps(
            prioritized_incident_cards(
                powerline_items()
            )
        )

        self.assertNotIn("call-service", result)
        self.assertNotIn("perform-action", result)

    def test_no_fake_confirmation(self):

        result = json.dumps(
            prioritized_incident_cards(
                correlation_items()
            )
        )

        self.assertNotIn(
            "confirmed_classification", result
        )


if __name__ == "__main__":
    unittest.main()
