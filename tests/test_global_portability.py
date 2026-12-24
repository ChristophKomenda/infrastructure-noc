"""Installation-independent discovery contracts."""

import json
import unittest
from pathlib import Path

from custom_components.infrastructure_noc.engine import (
    discover,
    dashboard,
)

from custom_components.infrastructure_noc.filters import (
    KEYS,
    filter_items,
    validate_config,
)


def fixture(
    eid="sensor.gateway_network_latency",
    platform="mqtt",
    name="Example Device",
    manufacturer="Example Vendor",
    model="Example Model",
    hidden=None,
    disabled=None,
):
    return discover(
        [{
            "entity_id": eid,
            "attributes": {},
        }],
        [{
            "entity_id": eid,
            "device_id": "test-device",
            "platform": platform,
            "hidden_by": hidden,
            "disabled_by": disabled,
        }],
        [{
            "id": "test-device",
            "name": name,
            "manufacturer": manufacturer,
            "model": model,
        }],
        [],
    )


class GlobalPortabilityTests(unittest.TestCase):

    def test_no_platform_blacklist(self):
        for platform in (
            "github_traffic",
            "marketplace",
            "weishaupt_wtc_lan",
            "mqtt",
            "custom_vendor",
        ):
            with self.subTest(platform=platform):
                self.assertEqual(
                    fixture(platform=platform)[0]["section"],
                    "Network",
                )

    def test_no_context_blacklist(self):
        for name in (
            "HAME Energy",
            "JPLS",
            "GitHub Traffic",
            "Generic Gateway",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    fixture(name=name)[0]["section"],
                    "Network",
                )

    def test_vendor_independent_cpu(self):
        for vendor in (
            "Example Vendor A",
            "Example Vendor B",
            "Unknown Vendor",
            "",
        ):
            with self.subTest(vendor=vendor):
                self.assertEqual(
                    fixture(
                        eid="sensor.edge_cpu_temperature",
                        manufacturer=vendor,
                    )[0]["section"],
                    "Server",
                )

    def test_no_platform_based_server_classification(self):
        for platform in (
            "pironman5", "windows2mqtt", "bitcoin_node_monitor",
            "bitcoin_pi_node", "custom_vendor", "mqtt",
        ):
            with self.subTest(platform=platform):
                self.assertEqual(
                    fixture(eid="sensor.room_humidity", platform=platform),
                    [],
                )
                for metric, section in (
                    ("sensor.edge_cpu_temperature", "Server"),
                    ("sensor.edge_board_temperature", "Server"),
                    ("sensor.edge_network_latency", "Network"),
                    ("sensor.endpoint_http_status", "Webservices"),
                    ("sensor.container_runtime_status", "Docker"),
                ):
                    self.assertEqual(
                        fixture(eid=metric, platform=platform)[0]["section"],
                        section,
                    )

    def test_platform_words_are_not_classification_context(self):
        for platform in ("server_monitor", "docker_monitor", "network_monitor"):
            with self.subTest(platform=platform):
                self.assertEqual(
                    fixture(eid="sensor.room_humidity", platform=platform),
                    [],
                )
                # Platforms remain available to both exclusion mechanisms.
                items = fixture(platform=platform)
                self.assertEqual(items[0]["platform"], platform)
                self.assertEqual(filter_items(
                    items, {"exclude_platforms": [platform]}
                ), [])
                self.assertEqual(filter_items(
                    items, {"exclude_contexts": [platform]}
                ), [])

    def test_device_brand_alone_is_not_a_server_metric(self):
        for device in ("Pironman 5", "Windows2MQTT", "Bitcoin Node Monitor"):
            with self.subTest(device=device):
                self.assertEqual(fixture(eid="sensor.room_humidity", name=device), [])
                self.assertEqual(
                    fixture(eid="sensor.edge_cpu_temperature", name=device)[0]["section"],
                    "Server",
                )

    def test_international_device_names(self):
        for name in (
            "Server Berlin",
            "Serveur Paris",
            "Servidor Madrid",
            "サーバー東京",
            "北京服务器",
            "خادم الشبكة",
        ):
            with self.subTest(name=name):
                self.assertEqual(
                    fixture(
                        eid="sensor.edge_cpu_temperature",
                        name=name,
                    )[0]["section"],
                    "Server",
                )

    def test_network_ipv6(self):
        self.assertEqual(
            fixture(
                eid="sensor.edge_ipv6_packet_loss",
            )[0]["section"],
            "Network",
        )

    def test_generic_http(self):
        self.assertEqual(
            fixture(
                eid="sensor.endpoint_http_status",
            )[0]["section"],
            "Webservices",
        )

    def test_generic_container(self):
        self.assertEqual(
            fixture(
                eid="sensor.container_runtime_status",
            )[0]["section"],
            "Docker",
        )

    def test_platform_filter(self):
        items = fixture(
            platform="weishaupt_wtc_lan"
        )

        self.assertEqual(
            filter_items(
                items,
                {"exclude_platforms": ["weishaupt_*"]},
            ),
            [],
        )

    def test_context_filter(self):
        items = fixture(name="HAME-Energy")

        self.assertEqual(
            filter_items(
                items,
                {"exclude_contexts": ["HAME Energy"]},
            ),
            [],
        )

    def test_context_boundary(self):
        items = fixture(name="JPLS2 Gateway")

        self.assertEqual(
            filter_items(
                items,
                {"exclude_contexts": ["JPLS"]},
            ),
            items,
        )

    def test_context_manufacturer(self):
        items = fixture(
            manufacturer="Example Corporation"
        )

        self.assertEqual(
            filter_items(
                items,
                {"exclude_contexts": [
                    "example corporation"
                ]},
            ),
            [],
        )

    def test_context_model(self):
        items = fixture(model="Example Gateway 42")

        self.assertEqual(
            filter_items(
                items,
                {"exclude_contexts": [
                    "gateway 42"
                ]},
            ),
            [],
        )

    def test_exclusion_wins(self):
        items = fixture(platform="marketplace")

        self.assertEqual(
            filter_items(
                items,
                {
                    "include_entities": ["sensor.*"],
                    "exclude_platforms": ["marketplace"],
                },
            ),
            [],
        )

    def test_legacy_config_supported(self):
        config = {
            "include_entities": [],
            "exclude_entities": ["sensor.debug_*"],
            "include_sections": ["Network"],
            "exclude_sections": [],
        }

        self.assertEqual(
            validate_config(config),
            config,
        )

        self.assertEqual(
            filter_items(fixture(), config),
            fixture(),
        )

    def test_empty_defaults(self):
        config = json.loads(
            Path("config.example.json").read_text()
        )

        self.assertEqual(set(config), KEYS)

        self.assertTrue(
            all(not value for value in config.values())
        )

    def test_invalid_context(self):
        for value in ("", ".*", "***", "   "):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_config({
                        "exclude_contexts": [value]
                    })

    def test_invalid_platform(self):
        with self.assertRaises(ValueError):
            validate_config({
                "exclude_platforms": "mqtt"
            })

    def test_unrelated_sensor(self):
        self.assertEqual(
            fixture(eid="sensor.room_humidity"),
            [],
        )

    def test_hidden_sensor(self):
        self.assertEqual(
            fixture(hidden="user"),
            [],
        )

    def test_disabled_sensor(self):
        self.assertEqual(
            fixture(disabled="user"),
            [],
        )

    def test_unsupported_domain(self):
        self.assertEqual(
            fixture(eid="switch.network"),
            [],
        )

    def test_empty_installation(self):
        self.assertEqual(
            discover([], [], [], []),
            [],
        )

    def test_internal_metadata_not_exported(self):
        items = fixture(
            platform="private_test_platform",
            manufacturer="Private Test Manufacturer",
        )

        result = json.dumps(dashboard(items))

        self.assertNotIn(
            "private_test_platform", result
        )

        self.assertNotIn(
            "Private Test Manufacturer", result
        )

    def test_native_translations(self):
        root = Path(
            "custom_components/infrastructure_noc"
        )

        for filename in (
            "strings.json",
            "translations/de.json",
            "translations/en.json",
        ):
            with self.subTest(filename=filename):
                data = json.loads(
                    (root / filename).read_text()
                )

                fields = data[
                    "options"
                ]["step"]["init"]["data"]

                self.assertEqual(set(fields), KEYS)

    def test_previous_exclusions_configurable(self):
        config = {
            "exclude_platforms": [
                "github_traffic",
                "marketplace",
                "weishaupt_wtc_lan",
            ],
            "exclude_contexts": [
                "hame energy",
                "jpls",
                "github traffic",
            ],
        }

        for platform in config["exclude_platforms"]:
            with self.subTest(platform=platform):
                self.assertEqual(
                    filter_items(
                        fixture(platform=platform),
                        config,
                    ),
                    [],
                )

        for name in config["exclude_contexts"]:
            with self.subTest(name=name):
                self.assertEqual(
                    filter_items(
                        fixture(name=name),
                        config,
                    ),
                    [],
                )

        self.assertEqual(
            filter_items(fixture(), config),
            fixture(),
        )


if __name__ == "__main__":
    unittest.main()
