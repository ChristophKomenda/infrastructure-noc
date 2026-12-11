"""Pure installation-independent discovery filters."""

import re
from fnmatch import fnmatchcase


KEYS = {
    "include_entities",
    "exclude_entities",
    "include_sections",
    "exclude_sections",
    "exclude_platforms",
    "exclude_contexts",
}

SECTIONS = {
    "Server",
    "Network",
    "Webservices",
    "Docker",
    "Security",
}


def normalize_context(value):
    return re.sub(
        r"[^a-z0-9]+",
        " ",
        value.lower(),
    ).strip()


def validate_config(data):
    if not isinstance(data, dict) or set(data) - KEYS:
        raise ValueError(
            "Unknown discovery configuration keys"
        )

    for key, values in data.items():

        if not isinstance(values, list) or any(
            not isinstance(v, str) or not v.strip()
            for v in values
        ):
            raise ValueError(
                f"{key} must be a list of non-empty strings"
            )

        if key.endswith("sections") and set(values) - SECTIONS:
            raise ValueError(
                f"Unknown section in {key}"
            )

        if key == "exclude_contexts" and any(
            not normalize_context(v)
            for v in values
        ):
            raise ValueError(
                "Context exclusions require normalized phrases"
            )

    return data


def filter_items(items, config):

    def matches(value, patterns):
        return any(
            fnmatchcase(value, p)
            for p in patterns
        )

    phrases = [
        normalize_context(v)
        for v in config.get("exclude_contexts", [])
    ]

    context_patterns = [
        re.compile(
            r"\b" + re.escape(phrase) + r"\b"
        )
        for phrase in phrases
        if phrase
    ]

    def excluded_context(item):
        context = normalize_context(
            item.get("context") or ""
        )

        return any(
            pattern.search(context)
            for pattern in context_patterns
        )

    return [
        item for item in items

        if (
            not config.get("include_entities")
            or matches(
                item["entity_id"],
                config["include_entities"],
            )
        )

        and not matches(
            item["entity_id"],
            config.get("exclude_entities", []),
        )

        and (
            not config.get("include_sections")
            or item["section"] in config["include_sections"]
        )

        and item["section"] not in config.get(
            "exclude_sections", []
        )

        and not matches(
            item.get("platform") or "",
            config.get("exclude_platforms", []),
        )

        and not excluded_context(item)
    ]
