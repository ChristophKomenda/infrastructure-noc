"""Compatibility helpers for Home Assistant registry collections."""

from collections.abc import Mapping


def iter_device_entries(devices):
    """Iterate device entries across old and new HA registry APIs.

    Older registries expose a mapping keyed by device ID.
    New registries expose a collection yielding device entries.

    Avoid deprecated mapping methods on modern collections.
    """
    for item in devices:
        if isinstance(item, str):
            # Legacy mappings iterate device identifiers.
            if not isinstance(devices, Mapping):
                raise TypeError(
                    "Unexpected device registry collection"
                )
            yield devices[item]
        else:
            # Modern collections iterate device entries directly.
            yield item
