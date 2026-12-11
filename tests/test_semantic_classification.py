"""Vendor-neutral semantic classification regression tests."""

import unittest

from custom_components.infrastructure_noc.engine import (
    discover,
    is_repository_statistic,
    words,
)


def classify(
    metric,
    platform="custom_monitor",
    device="Example Container Repository",
    eid="sensor.example_container_metric",
):
    items = discover(
        [{
            "entity_id": eid,
            "attributes": {
                "friendly_name": device + " " + metric,
            },
        }],
        [{
            "entity_id": eid,
            "platform": platform,
            "original_name": metric,
            "device_id": "test-device",
        }],
        [{
            "id": "test-device",
            "name": device,
        }],
        [],
    )

    return items[0]["section"] if items else None


class SemanticClassificationTests(unittest.TestCase):

    def test_repository_clones(self):
        self.assertIsNone(
            classify("Clones (14 days)")
        )

    def test_repository_unique_cloners(self):
        self.assertIsNone(
            classify("Unique cloners (14 days)")
        )

    def test_repository_unique_visitors(self):
        self.assertIsNone(
            classify("Unique visitors (14 days)")
        )

    def test_repository_views(self):
        self.assertIsNone(
            classify("Views (14 days)")
        )

    def test_platform_independence(self):
        for platform in (
            "mqtt",
            "custom_monitor",
            "github_traffic",
            "example_provider",
        ):
            with self.subTest(platform=platform):
                self.assertIsNone(
                    classify(
                        "Clones (14 days)",
                        platform=platform,
                    )
                )

    def test_device_name_independence(self):
        for device in (
            "Example Docker Repository",
            "Generic Server Repository",
            "Network Monitoring Project",
        ):
            with self.subTest(device=device):
                self.assertIsNone(
                    classify(
                        "Unique visitors (14 days)",
                        device=device,
                    )
                )

    def test_real_container_cpu(self):
        self.assertEqual(
            classify("Container CPU usage"),
            "Docker",
        )

    def test_real_container_memory(self):
        self.assertEqual(
            classify("Container memory usage"),
            "Docker",
        )

    def test_real_container_restart_count(self):
        self.assertEqual(
            classify("Container restart count"),
            "Docker",
        )

    def test_real_container_health(self):
        self.assertEqual(
            classify("Container health status"),
            "Docker",
        )

    def test_generic_platform_not_excluded(self):
        self.assertEqual(
            classify(
                "Container runtime status",
                platform="github_traffic",
            ),
            "Docker",
        )

    def test_complete_metric_match(self):
        for metric in (
            "CPU usage",
            "Container health status",
            "Network download speed",
            "Disk clone operation status",
            "Repository server CPU temperature",
        ):
            with self.subTest(metric=metric):
                self.assertFalse(
                    is_repository_statistic(
                        words(metric)
                    )
                )

    def test_generic_host_cpu_remains_server(self):
        self.assertEqual(
            classify(
                "CPU usage",
                device="Generic Linux Host",
                eid="sensor.host_cpu_usage",
            ),
            "Server",
        )

    def test_generic_host_memory_remains_server(self):
        self.assertEqual(
            classify(
                "Memory usage",
                device="Generic Linux Host",
                eid="sensor.host_memory_usage",
            ),
            "Server",
        )

    def test_container_ram(self):
        self.assertEqual(
            classify("Container RAM usage"),
            "Docker",
        )

    def test_container_processor(self):
        self.assertEqual(
            classify("Container processor usage"),
            "Docker",
        )

    def test_normalized_period(self):
        self.assertTrue(
            is_repository_statistic(
                words("Views (last 7 days)")
            )
        )


if __name__ == "__main__":
    unittest.main()
