"""Live Lovelace cards for existing diagnostic entities."""

from .intelligence import intelligence_groups
from .security import (
    PROVIDER as FIREWALL_PROVIDER,
    firewall_title,
    firewall_provider_card,
)


CORRELATION_OVERVIEW = (
    ("status", "Infrastructure health"),
    ("diagnosis", "Current diagnosis"),
    ("agents_online", "Monitoring agents online"),
)

CORRELATION_DETAIL = (
    ("status", "Infrastructure health"),
    ("diagnosis", "Current diagnosis"),
    ("detail", "Diagnostic detail"),
    ("agents_online", "Monitoring agents online"),
    ("primary_status", "Primary agent"),
    ("secondary_status", "Secondary agent"),
    ("snapshot_age_max", "Maximum snapshot age"),
    ("snapshot_skew", "Snapshot difference"),
)

POWERLINE_OVERVIEW = (
    ("network_health", "Network health"),
    ("diagnostics_fresh", "Diagnostics fresh"),
    ("network_problem", "Network problem"),
    ("recommended_action", "Recommended action"),
)

POWERLINE_DETAIL = (
    ("network_health", "Network health"),
    ("diagnostics_fresh", "Diagnostics fresh"),
    ("network_problem", "Network problem"),
    ("affected_adapters", "Affected adapters"),
    ("degraded_adapters", "Degraded adapters"),
    ("flapping_adapters", "Flapping adapters"),
    ("missing_adapters", "Missing adapters"),
    ("recommended_action", "Recommended action"),
)


def provider_title(group):

    if group["provider"] == "infrastructure-ha-monitor":
        return "Infrastructure Correlation"

    if group["provider"] == FIREWALL_PROVIDER:
        return firewall_title(group)

    return f'Powerline Intelligence · {group["source_id"]}'


def provider_card(group, detail=False):
    """Reference live entities instead of embedding state values."""

    if group["provider"] == FIREWALL_PROVIDER:
        return firewall_provider_card(group, detail)

    if group["provider"] == "infrastructure-ha-monitor":
        fields = (
            CORRELATION_DETAIL
            if detail else CORRELATION_OVERVIEW
        )
    else:
        fields = (
            POWERLINE_DETAIL
            if detail else POWERLINE_OVERVIEW
        )

    entities = group["entities"]

    rows = [
        {
            "entity": entities[field],
            "name": label,
        }
        for field, label in fields
        if field in entities
    ]

    if not rows:
        return None

    return {
        "type": "entities",
        "title": provider_title(group),
        "show_header_toggle": False,
        "entities": rows,
    }


def coverage_card(group):
    """Explain incomplete identity mappings without guessing health."""

    missing = len(group["missing_fields"])
    ambiguous = len(group["ambiguous_fields"])

    if not missing and not ambiguous:
        return None

    return {
        "type": "markdown",
        "content": (
            "Some diagnostic fields are not available "
            "in this dashboard discovery.\n\n"
            f"- Missing or unresolved fields: {missing}\n"
            f"- Ambiguous fields: {ambiguous}\n\n"
            "This describes discovery coverage, "
            "not infrastructure health."
        ),
    }


def intelligence_cards(items, detail=False):

    groups = intelligence_groups(items)

    if not groups:
        return []

    cards = [{
        "type": "markdown",
        "content": (
            "## Infrastructure Intelligence\n\n"
            "**See. Understand. Act.**\n\n"
            "Review live provider diagnostics and "
            "their recommended next steps.\n\n"
            "Unknown, unavailable and learning states "
            "do not establish healthy infrastructure."
        ),
    }]

    for group in groups:

        card = provider_card(group, detail=detail)

        if card is not None:
            cards.append(card)

        coverage = coverage_card(group)

        if coverage is not None:
            cards.append(coverage)

    if detail:
        cards.append({
            "type": "markdown",
            "content": (
                "### Interpret the evidence\n\n"
                "Correlation classifications describe "
                "observed infrastructure symptoms.\n\n"
                "Snapshot age and availability provide "
                "context; they do not prove root cause.\n\n"
                "Powerline learning requires sufficient "
                "valid measurements. PHY estimates are "
                "not measured application throughput.\n\n"
                "Recommendations are advisory. "
                "No automatic remediation is performed."
            ),
        })

    return cards
