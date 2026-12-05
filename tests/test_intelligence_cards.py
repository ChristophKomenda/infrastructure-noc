import json
import unittest

from custom_components.infrastructure_noc import engine

from custom_components.infrastructure_noc.intelligence import (
    CORRELATION_FIELDS,
    POWERLINE_FIELDS,
    POWERLINE_BINARY,
)

from custom_components.infrastructure_noc.intelligence_cards import (
    intelligence_cards,
)


def diagnostic_item(provider, field, node="pi5"):

    domain = (
        "binary_sensor"
        if provider == "powerline2mqtt"
        and field in POWERLINE_BINARY
        else "sensor"
    )

    eid = f"{domain}.{provider.replace('-', '_')}_{node}_{field}"

    return {
        "entity_id": eid,
        "section": (
            "Network"
            if provider == "powerline2mqtt"
            else "Server"
        ),
        "device": provider,
        "device_id": node,
        "area": "Test",
        "wan_resilience": False,
        "problem_on": field == "network_problem",
        "connection_off": False,
        "http": False,
        "intelligence": {
            "provider": provider,
            "source_id": (
                node if provider == "powerline2mqtt"
                else "correlation"
            ),
            "field": field,
        },
    }


def complete_items():

    return [
        diagnostic_item(
            "infrastructure-ha-monitor", field
        )
        for field in sorted(CORRELATION_FIELDS)
    ] + [
        diagnostic_item("powerline2mqtt", field)
        for field in sorted(POWERLINE_FIELDS)
    ]


def cards_of_type(cards, kind):

    return [
        card for card in cards
        if card["type"] == kind
    ]


def view(config, path):

    return next(
        value for value in config["views"]
        if value["path"] == path
    )


class IntelligenceCardsTests(unittest.TestCase):

    def test_empty_intelligence(self):

        self.assertEqual(
            intelligence_cards([]), []
        )

    def test_empty_dashboard_unchanged(self):

        result = engine.dashboard([])

        self.assertEqual(
            [v["path"] for v in result["views"]],
            ["overview", "incidents"],
        )

    def test_overview_contains_both_providers(self):

        cards = intelligence_cards(complete_items())

        titles = {
            card["title"]
            for card in cards_of_type(cards, "entities")
        }

        self.assertEqual(titles, {
            "Infrastructure Correlation",
            "Powerline Intelligence · pi5",
        })

    def test_overview_is_compact(self):

        cards = cards_of_type(
            intelligence_cards(complete_items()),
            "entities",
        )

        self.assertEqual(
            sorted(len(c["entities"]) for c in cards),
            [3, 4],
        )

    def test_detail_contains_all_fields(self):

        cards = cards_of_type(
            intelligence_cards(
                complete_items(), detail=True
            ),
            "entities",
        )

        self.assertEqual(
            sorted(len(c["entities"]) for c in cards),
            [8, 8],
        )

    def test_cards_reference_live_entities(self):

        items = complete_items()

        expected = {
            item["entity_id"] for item in items
        }

        cards = cards_of_type(
            intelligence_cards(items, detail=True),
            "entities",
        )

        actual = {
            row["entity"]
            for card in cards
            for row in card["entities"]
        }

        self.assertEqual(expected, actual)

    def test_no_static_state_values(self):

        items = complete_items()

        for item in items:
            item["state"] = "healthy"

        initial = intelligence_cards(items)

        for item in items:
            item["state"] = "critical"

        self.assertEqual(
            initial, intelligence_cards(items)
        )

    def test_json_serialization(self):

        config = engine.dashboard(complete_items())

        self.assertEqual(
            json.loads(json.dumps(config)), config
        )

    def test_intelligence_view_added(self):

        config = engine.dashboard(complete_items())

        self.assertEqual(
            view(config, "intelligence")["title"],
            "Intelligence",
        )

    def test_overview_navigation_uses_path(self):

        config = engine.dashboard(
            complete_items(),
            path="my-custom-noc",
        )

        buttons = cards_of_type(
            view(config, "overview")["cards"],
            "button",
        )

        navigation = next(
            button for button in buttons
            if button["name"] == "Intelligence"
        )

        self.assertEqual(
            navigation["tap_action"]["navigation_path"],
            "/my-custom-noc/intelligence",
        )

    def test_existing_views_preserved(self):

        config = engine.dashboard(complete_items())

        paths = {
            value["path"] for value in config["views"]
        }

        self.assertTrue({
            "overview",
            "server",
            "network",
            "incidents",
        } <= paths)

    def test_no_duplicates_in_provider_detail(self):

        items = complete_items() * 2

        cards = cards_of_type(
            intelligence_cards(items, detail=True),
            "entities",
        )

        for card in cards:

            ids = [
                row["entity"] for row in card["entities"]
            ]

            self.assertEqual(
                len(ids), len(set(ids))
            )

    def test_partial_provider_coverage(self):

        items = [
            diagnostic_item(
                "powerline2mqtt", "network_health"
            )
        ]

        cards = intelligence_cards(items)

        markdown = " ".join(
            c["content"]
            for c in cards_of_type(cards, "markdown")
        )

        self.assertIn(
            "Missing or unresolved fields: 7",
            markdown,
        )

    def test_ambiguous_field_not_guessed(self):

        first = diagnostic_item(
            "powerline2mqtt", "network_health"
        )

        second = dict(
            first, entity_id="sensor.other_network_health"
        )

        cards = intelligence_cards([first, second])

        self.assertEqual(
            cards_of_type(cards, "entities"), []
        )

        self.assertIn(
            "Ambiguous fields: 1",
            json.dumps(cards),
        )

    def test_multiple_collectors_remain_independent(self):

        items = [
            diagnostic_item(
                "powerline2mqtt",
                "network_health",
                node=node,
            )
            for node in ("pi5", "pi2")
        ]

        cards = cards_of_type(
            intelligence_cards(items),
            "entities",
        )

        self.assertEqual(len(cards), 2)

    def test_no_entity_switches(self):

        cards = cards_of_type(
            intelligence_cards(complete_items()),
            "entities",
        )

        self.assertTrue(all(
            card["show_header_toggle"] is False
            for card in cards
        ))

    def test_learning_semantics_documented(self):

        cards = intelligence_cards(complete_items())

        self.assertIn(
            "learning states",
            cards[0]["content"],
        )

    def test_root_cause_limitations(self):

        cards = intelligence_cards(
            complete_items(), detail=True
        )

        self.assertIn(
            "do not prove root cause",
            cards[-1]["content"],
        )

    def test_no_fabricated_confirmation_entity(self):

        cards = intelligence_cards(
            complete_items(), detail=True
        )

        for card in cards_of_type(cards, "entities"):
            for row in card["entities"]:
                self.assertNotIn(
                    "confirmation",
                    row["entity"],
                )

    def test_renamed_entity_referenced(self):

        item = diagnostic_item(
            "powerline2mqtt", "network_health"
        )

        item["entity_id"] = "sensor.custom_health_name"

        cards = cards_of_type(
            intelligence_cards([item]),
            "entities",
        )

        self.assertEqual(
            cards[0]["entities"][0]["entity"],
            "sensor.custom_health_name",
        )


if __name__ == "__main__":
    unittest.main()
