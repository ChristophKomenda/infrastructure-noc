import unittest

from collections import UserDict
from collections.abc import Mapping
from dataclasses import dataclass

from custom_components.infrastructure_noc.registry_compat import (
    iter_device_entries,
)


@dataclass(frozen=True)
class Device:
    id: str
    name: str


class ModernCollection:
    """Modern read-only device collection."""

    def __init__(self, entries):
        self.entries = tuple(entries)

    def __iter__(self):
        return iter(self.entries)

    def values(self):
        raise AssertionError(
            "Deprecated values() must not be used"
        )

    def keys(self):
        raise AssertionError(
            "Deprecated keys() must not be used"
        )

    def get(self, key):
        raise AssertionError(
            "Deprecated get() must not be used"
        )

    def __getitem__(self, key):
        raise AssertionError(
            "Deprecated lookup must not be used"
        )


class ModernMappingShim(Mapping):
    """Modern collection retaining legacy mapping methods."""

    def __init__(self, entries):
        self.entries = tuple(entries)

    def __iter__(self):
        return iter(self.entries)

    def __len__(self):
        return len(self.entries)

    def __getitem__(self, key):
        raise AssertionError(
            "Modern collection must not use mapping lookup"
        )

    def values(self):
        raise AssertionError(
            "Modern collection must not use values()"
        )


class RegistryCompatibilityTests(unittest.TestCase):

    def setUp(self):
        self.first = Device("device-1", "Primary")
        self.second = Device("device-2", "Secondary")

    def test_legacy_dictionary(self):
        devices = {
            self.first.id: self.first,
            self.second.id: self.second,
        }

        self.assertEqual(
            list(iter_device_entries(devices)),
            [self.first, self.second],
        )

    def test_legacy_mapping(self):
        devices = UserDict({
            self.first.id: self.first,
            self.second.id: self.second,
        })

        self.assertEqual(
            list(iter_device_entries(devices)),
            [self.first, self.second],
        )

    def test_modern_collection(self):
        devices = ModernCollection([
            self.first,
            self.second,
        ])

        self.assertEqual(
            list(iter_device_entries(devices)),
            [self.first, self.second],
        )

    def test_modern_mapping_shim(self):
        devices = ModernMappingShim([
            self.first,
            self.second,
        ])

        self.assertEqual(
            list(iter_device_entries(devices)),
            [self.first, self.second],
        )

    def test_empty_legacy_collection(self):
        self.assertEqual(
            list(iter_device_entries({})),
            [],
        )

    def test_empty_modern_collection(self):
        self.assertEqual(
            list(iter_device_entries(
                ModernCollection([])
            )),
            [],
        )

    def test_device_identity_preserved(self):
        devices = ModernCollection([self.first])

        result = list(iter_device_entries(devices))

        self.assertIs(result[0], self.first)

    def test_single_device_legacy(self):
        result = list(iter_device_entries({
            self.first.id: self.first,
        }))

        self.assertEqual(result, [self.first])

    def test_iteration_order_preserved(self):
        devices = ModernCollection([
            self.second,
            self.first,
        ])

        self.assertEqual(
            list(iter_device_entries(devices)),
            [self.second, self.first],
        )

    def test_invalid_key_only_collection(self):
        with self.assertRaises(TypeError):
            list(iter_device_entries(["device-1"]))

    def test_iteration_does_not_modify_mapping(self):
        devices = {
            self.first.id: self.first,
        }

        before = devices.copy()

        list(iter_device_entries(devices))

        self.assertEqual(devices, before)


if __name__ == "__main__":
    unittest.main()
