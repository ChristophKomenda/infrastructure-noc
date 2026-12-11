"""Registry-based discovery of known diagnostic providers."""

import re
from collections import defaultdict

from .security import (
    PROVIDER as FIREWALL_PROVIDER,
    FIELDS as FIREWALL_FIELDS,
    RAW_FIELDS as FIREWALL_RAW_FIELDS,
    identify_firewall,
)


CORRELATION_FIELDS = frozenset({
    "status",
    "diagnosis",
    "detail",
    "agents_online",
    "primary_status",
    "secondary_status",
    "snapshot_skew",
    "snapshot_age_max",
})

POWERLINE_FIELDS = frozenset({
    "network_health",
    "affected_adapters",
    "degraded_adapters",
    "flapping_adapters",
    "missing_adapters",
    "recommended_action",
    "network_problem",
    "diagnostics_fresh",
})

POWERLINE_BINARY = frozenset({
    "network_problem",
    "diagnostics_fresh",
})

CORRELATION_PREFIX = "infra_correlation_"

POWERLINE_PATTERN = re.compile(
    r"^powerline2mqtt_"
    r"([A-Za-z0-9_.-]{1,128})"
    r"_intelligence_([a-z_]+)$"
)


def identify_intelligence(entity):
    """Recognize known MQTT identities without name heuristics."""

    if not isinstance(entity, dict):
        return None

    firewall = identify_firewall(entity)

    if firewall is not None:
        return firewall

    if entity.get("platform") != "mqtt":
        return None

    if entity.get("disabled_by") or entity.get("hidden_by"):
        return None

    uid = entity.get("unique_id")
    eid = entity.get("entity_id")

    if not isinstance(uid, str) or not isinstance(eid, str):
        return None

    if len(uid) > 512 or len(eid) > 512:
        return None

    if uid.startswith(CORRELATION_PREFIX):

        field = uid[len(CORRELATION_PREFIX):]

        if field not in CORRELATION_FIELDS:
            return None

        if not eid.startswith("sensor."):
            return None

        return {
            "provider": "infrastructure-ha-monitor",
            "source_id": "correlation",
            "field": field,
        }

    match = POWERLINE_PATTERN.fullmatch(uid)

    if not match:
        return None

    node, field = match.groups()

    if field not in POWERLINE_FIELDS:
        return None

    domain = (
        "binary_sensor"
        if field in POWERLINE_BINARY
        else "sensor"
    )

    if not eid.startswith(domain + "."):
        return None

    return {
        "provider": "powerline2mqtt",
        "source_id": node,
        "field": field,
    }


def intelligence_groups(items):
    """Group discovered entities by provider and source.

    Conflicting field identities are omitted rather than
    selecting an arbitrary entity.
    """

    candidates = defaultdict(
        lambda: defaultdict(set)
    )

    for item in items:

        identity = item.get("intelligence")
        eid = item.get("entity_id")

        if not isinstance(identity, dict):
            continue

        if not isinstance(eid, str):
            continue

        provider = identity.get("provider")
        source = identity.get("source_id")
        field = identity.get("field")

        if not all(
            isinstance(value, str) and value
            for value in (provider, source, field)
        ):
            continue

        if provider == "infrastructure-ha-monitor":
            if source != "correlation":
                continue
            if field not in CORRELATION_FIELDS:
                continue
            if not eid.startswith("sensor."):
                continue

        elif provider == FIREWALL_PROVIDER:
            if field not in FIREWALL_FIELDS:
                continue
            if not re.fullmatch(r"[0-9a-f]{20}", source):
                continue
            if not eid.startswith("sensor."):
                continue

        elif provider == "powerline2mqtt":
            if field not in POWERLINE_FIELDS:
                continue
            domain = (
                "binary_sensor"
                if field in POWERLINE_BINARY
                else "sensor"
            )
            if not eid.startswith(domain + "."):
                continue

        else:
            continue

        candidates[(provider, source)][field].add(eid)

    result = []

    for (provider, source), fields in sorted(
        candidates.items()
    ):

        valid = {
            field: next(iter(ids))
            for field, ids in sorted(fields.items())
            if len(ids) == 1
        }

        ambiguous = sorted(
            field for field, ids in fields.items()
            if len(ids) > 1
        )

        expected = (
            CORRELATION_FIELDS
            if provider == "infrastructure-ha-monitor"
            else FIREWALL_RAW_FIELDS
            if provider == FIREWALL_PROVIDER
            else POWERLINE_FIELDS
        )

        result.append({
            "provider": provider,
            "source_id": source,
            "entities": valid,
            "missing_fields": sorted(
                expected - set(valid)
            ),
            "ambiguous_fields": ambiguous,
        })

    return result
