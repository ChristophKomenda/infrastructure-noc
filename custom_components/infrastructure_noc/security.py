"""Passive Linux Firewall Monitor provider."""

import re

PROVIDER = "linux-firewall-monitor"

RAW_FIELDS = frozenset({
    "firewall_active",
    "firewall_autostart",
    "firewall_backend",
    "ipv4_input_policy",
    "ipv6_input_policy",
    "ipv4_forward_policy",
    "ipv6_forward_policy",
    "ssh_password_login_disabled",
    "ssh_root_login_disabled",
    "ssh_keyboard_interactive_disabled",
    "ufw_rule_count",
    "ufw_global_allow_count",
    "docker_published_binding_count",
    "docker_user_ipv4_rules",
    "docker_user_ipv6_rules",
    "docker_review_required",
    "listener_count",
    "configuration_drift",
    "collection_complete",
})

FIELDS = RAW_FIELDS | {"security_summary"}

OVERVIEW_FIELDS = (
    "security_summary",
    "collection_complete",
    "firewall_active",
    "configuration_drift",
    "docker_review_required",
)

TRUE = ("True", "true", "1")
FALSE = ("False", "false", "0")
UNKNOWN = ("unknown", "unavailable")


def identify_firewall(entity):
    if not isinstance(entity, dict):
        return None

    if entity.get("disabled_by") or entity.get("hidden_by"):
        return None

    uid = entity.get("unique_id")
    eid = entity.get("entity_id")

    if not isinstance(uid, str) or not isinstance(eid, str):
        return None

    if len(uid) > 512 or len(eid) > 512:
        return None

    if not eid.startswith("sensor."):
        return None

    platform = entity.get("platform")

    if platform == "mqtt":
        match = re.fullmatch(
            r"lfm_([0-9a-f]{20})_([a-z0-9_]+)", uid
        )

        if not match:
            return None

        source, field = match.groups()

        if field not in RAW_FIELDS:
            return None

    elif platform == "linux_firewall_monitor":
        match = re.fullmatch(
            r"([0-9a-f]{20})_security_summary", uid
        )

        if not match:
            return None

        source = match.group(1)
        field = "security_summary"

    else:
        return None

    return {
        "provider": PROVIDER,
        "source_id": source,
        "field": field,
    }


def firewall_title(group):
    return "Linux Firewall Monitor · " + group["source_id"]


def firewall_provider_card(group, detail=False):
    fields = sorted(FIELDS) if detail else OVERVIEW_FIELDS
    entities = group["entities"]

    rows = [
        {
            "entity": entities[field],
            "name": field.replace("_", " ").capitalize(),
        }
        for field in fields
        if field in entities
    ]

    if not rows:
        return None

    return {
        "type": "entities",
        "title": firewall_title(group),
        "show_header_toggle": False,
        "entities": rows,
    }


def state_condition(entity, values):
    conditions = [
        {
            "condition": "state",
            "entity": entity,
            "state": value,
        }
        for value in values
    ]

    if len(conditions) == 1:
        return conditions[0]

    return {
        "condition": "or",
        "conditions": conditions,
    }


def incident(group, priority, conditions, title, action):
    rows = firewall_provider_card(group, detail=True)

    return priority, {
        "type": "conditional",
        "conditions": conditions,
        "card": {
            "type": "vertical-stack",
            "cards": [
                {
                    "type": "markdown",
                    "content": (
                        f"### {title}\n\n"
                        f"{firewall_title(group)}\n\n"
                        f"{action}\n\n"
                        "Advisory observation; "
                        "not a confirmed vulnerability."
                    ),
                },
                rows,
            ],
        },
    }


def firewall_incident_entries(group):
    entities = group["entities"]
    result = []

    summary = entities.get("security_summary")
    complete = entities.get("collection_complete")

    # Prefer the native summary where available.
    if summary:
        result.append(incident(
            group, 2,
            [state_condition(summary, ("review_required",))],
            "Security configuration review required",
            "Review the provider findings and host settings.",
        ))

        result.append(incident(
            group, 3,
            [{
                "condition": "state",
                "entity": summary,
                "state_not": [
                    "review_required", "no_findings"
                ],
            }],
            "Security assessment unavailable",
            "Check collector availability and MQTT telemetry.",
        ))

        return result

    # Without a collector status, avoid inferring health.
    if not complete:
        return result

    fresh = state_condition(complete, TRUE)

    result.append(incident(
        group, 3,
        [{
            "condition": "state",
            "entity": complete,
            "state_not": list(TRUE),
        }],
        "Firewall observation incomplete or unavailable",
        "Check collector status and telemetry expiry.",
    ))

    checks = (
        (
            "firewall_active", FALSE, 2,
            "UFW reported inactive",
            "Verify the intended host firewall configuration.",
        ),
        (
            "configuration_drift", TRUE, 2,
            "Firewall configuration changed",
            "Compare observations with the approved baseline.",
        ),
        (
            "docker_review_required", TRUE, 4,
            "Docker exposure review",
            "Review published bindings and firewall policy.",
        ),
        (
            "ssh_password_login_disabled", FALSE, 4,
            "SSH password authentication review",
            "Review the intended SSH authentication policy.",
        ),
        (
            "ssh_root_login_disabled", FALSE, 4,
            "SSH root login policy review",
            "Review the effective default SSH configuration.",
        ),
        (
            "ssh_keyboard_interactive_disabled", FALSE, 4,
            "SSH keyboard-interactive authentication review",
            "Review the intended authentication policy.",
        ),
    )

    for field, values, priority, title, action in checks:
        eid = entities.get(field)

        if not eid:
            continue

        result.append(incident(
            group, priority,
            [fresh, state_condition(eid, values)],
            title, action,
        ))

    return result
