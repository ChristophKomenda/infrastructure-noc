# Configurable Discovery

New in v1.4.0-rc.2.

All installation-specific exclusions are optional
and default to empty.

| Filter | Matching |
| --- | --- |
| include_entities | Entity ID glob patterns |
| exclude_entities | Entity ID glob patterns |
| include_sections | Exact section names |
| exclude_sections | Exact section names |
| exclude_platforms | Registry platform glob patterns |
| exclude_contexts | Normalized ASCII word phrases |

Platform matching is case-sensitive.

Context matching is case-insensitive.
Punctuation and separators are normalized to spaces.
Context patterns are literal normalized phrases,
not regular expressions or glob patterns.

Full multilingual context matching is not supported
by the current normalization algorithm.

## Native integration

Open the Infrastructure NOC integration options
and enter comma-separated filter values.

Reopen the dashboard after applying changes.

## Standalone CLI

Use config.local.json or your existing configuration.

Existing four-key configurations remain valid.

## Optional migration

To reproduce the previous installation-specific
exclusions, merge these fields into your configuration:

```json
{
  "exclude_platforms": [
    "github_traffic",
    "marketplace",
    "weishaupt_wtc_lan"
  ],
  "exclude_contexts": [
    "hame energy",
    "jpls",
    "github traffic"
  ]
}
```

No automatic configuration migration is applied.

Additional entities may appear after upgrading.
Review discovery results before applying changes.

Discovery is heuristic and may produce false positives.
Removing platform exclusions does not guarantee
that every discovered metric is relevant.

See [Global Portability](../PORTABILITY.md).

Thanks to @fidpa for the constructive feedback
in issue #6.
