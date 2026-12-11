"""Presentation-only prioritization of live provider indicators."""

from .intelligence import intelligence_groups
from .intelligence_cards import provider_title
from .security import (
    PROVIDER as FIREWALL_PROVIDER,
    firewall_incident_entries,
)


UNKNOWN = ("unknown", "unavailable")

POWERLINE_PROBLEMS = (
    "degraded",
    "flapping",
    "missing",
    "combined_instability",
)

POWERLINE_SUSPECTED = (
    "suspected_missing",
    "suspected_degradation",
)

PRIORITIES = (
    (1, "Critical infrastructure"),
    (2, "Degraded or suspected conditions"),
    (3, "Observation unavailable"),
    (4, "Learning and advisory information"),
)


def state_condition(entity, state):

    return {
        "condition": "state",
        "entity": entity,
        "state": state,
    }


def any_state(entity, states):

    conditions = [
        state_condition(entity, state)
        for state in states
    ]

    if len(conditions) == 1:
        return conditions[0]

    return {
        "condition": "or",
        "conditions": conditions,
    }


def all_conditions(*conditions):

    return {
        "condition": "and",
        "conditions": list(conditions),
    }


def conditional_card(group, conditions, title, action):

    entities = group["entities"]

    if group["provider"] == "infrastructure-ha-monitor":
        order = (
            "status",
            "diagnosis",
            "detail",
            "agents_online",
            "snapshot_age_max",
        )
    else:
        order = (
            "network_health",
            "diagnostics_fresh",
            "network_problem",
            "affected_adapters",
            "recommended_action",
        )

    rows = [
        entities[field]
        for field in order
        if field in entities
    ]

    return {
        "type": "conditional",
        "conditions": conditions,
        "card": {
            "type": "vertical-stack",
            "cards": [
                {
                    "type": "markdown",
                    "content": (
                        f"### {title}\n\n"
                        f"**{provider_title(group)}**\n\n"
                        f"{action}"
                    ),
                },
                {
                    "type": "entities",
                    "show_header_toggle": False,
                    "entities": rows,
                },
            ],
        },
    }


def correlation_cards(group):

    entities = group["entities"]
    status = entities.get("status")

    if not status:
        return []

    result = []

    for priority, states, title, action in (
        (
            1,
            ("critical",),
            "Critical classification",
            "Review the reported diagnosis and affected hosts.",
        ),
        (
            2,
            ("degraded",),
            "Degraded classification",
            "Review connectivity, service and host indicators.",
        ),
        (
            3,
            UNKNOWN,
            "Correlation assessment unavailable",
            "Check agent availability and snapshot age.",
        ),
    ):

        result.append((
            priority,
            conditional_card(
                group,
                [any_state(status, states)],
                title,
                action,
            ),
        ))

    return result


def powerline_cards(group):

    entities = group["entities"]

    health = entities.get("network_health")
    fresh = entities.get("diagnostics_fresh")

    result = []

    if not health or not fresh:
        return []

    fresh_condition = state_condition(fresh, "on")

    for priority, states, title, action in (
        (
            2,
            POWERLINE_PROBLEMS,
            "Observed Powerline problem",
            "Review the provider recommendation and link evidence.",
        ),
        (
            2,
            POWERLINE_SUSPECTED,
            "Suspected Powerline problem",
            "Collect further observations before confirming a problem.",
        ),
        (
            4,
            ("learning",),
            "Adaptive baseline learning",
            "Allow additional successful measurements.",
        ),
    ):

        result.append((
            priority,
            conditional_card(
                group,
                [
                    fresh_condition,
                    any_state(health, states),
                ],
                title,
                action,
            ),
        ))

    unavailable = {
        "condition": "or",
        "conditions": [
            {
                "condition": "state",
                "entity": fresh,
                "state_not": "on",
            },
            any_state(health, UNKNOWN),
        ],
    }

    result.append((
        3,
        conditional_card(
            group,
            [unavailable],
            "Powerline observation unavailable",
            "Check collector availability and diagnostic freshness.",
        ),
    ))

    return result


def prioritized_entries(items):

    entries = []

    for group in intelligence_groups(items):

        if group["provider"] == "infrastructure-ha-monitor":
            entries.extend(correlation_cards(group))

        elif group["provider"] == "powerline2mqtt":
            entries.extend(powerline_cards(group))

        elif group["provider"] == FIREWALL_PROVIDER:
            entries.extend(firewall_incident_entries(group))

    return sorted(entries, key=lambda entry: entry[0])


def prioritized_incident_cards(items):

    entries = prioritized_entries(items)

    if not entries:
        return []

    cards = [{
        "type": "markdown",
        "content": (
            "## Prioritized diagnostics\n\n"
            "**See. Understand. Act.**\n\n"
            "Provider classifications are presented "
            "in priority order. Unknown observations "
            "are not confirmed outages. Learning is "
            "informational, not an incident.\n\n"
            "Priorities are presentation guidance, "
            "not a new diagnosis or root-cause analysis."
        ),
    }]

    cards.extend(card for _, card in entries)

    return cards


def covered_powerline_problem_entities(items):

    result = set()

    for group in intelligence_groups(items):

        if group["provider"] != "powerline2mqtt":
            continue

        fields = group["entities"]

        if all(
            field in fields
            for field in (
                "network_health",
                "diagnostics_fresh",
                "network_problem",
            )
        ):

            result.add(fields["network_problem"])

    return result
