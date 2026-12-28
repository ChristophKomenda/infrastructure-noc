# v1.1.2 — Discovery filter maintenance

- Use suggested values instead of defaults in the Home Assistant options flow, so saved discovery filters can be cleared.
- Align the CLI and integration versions.
- Minimal backport to v1.1.1; no v1.2–v1.4 feature changes.

Addresses the follow-up review in hacs/default#15895. No new live Home Assistant deployment is claimed.

# v1.1.1 — HACS review maintenance

- Remove installation-specific exclusions, platform allowlists and vendor-name classification heuristics from shared discovery.
- Recognize infrastructure by generic metric and device context; keep entity and section filters unchanged.
- Distinguish repository audience statistics by metric identity and prioritize explicit container resource metrics.
- Document HACS/Marketplace installation, custom repository fallback and native setup ahead of the standalone CLI.
- Add regression coverage for platform independence, vendor neutrality and existing filters.

This maintenance candidate is based on v1.1.0, without the v1.2–v1.4 feature series. Discovery coverage may change after upgrading; review generated dashboards before applying. No new Home Assistant runtime validation or stable release is claimed.

Addresses HACS review feedback in hacs/default#15895.

# v1.1.0 (candidate)

- Native read-only HA integration and dashboard strategy.
- Shared discovery and filtering engine.
- Config and options flows, English and German translations.
- HACS manifest and validation workflows.
- Native runtime and catalog validation pending.

# Changelog

## 1.0.0 (release candidate)

- Passive HA discovery, integration-aware classification and native dashboards.
- Conditional incident views and device grouping.
- Explicit adoption, continuous reconciliation, backup and manual-edit protection.
- Optional entity and section filters with validation.
- Linux systemd installation, conservative uninstall and existing-install upgrade.
- Source-only repository staging, CI matrix, dependency audit and candidate packaging.
- Live Raspberry Pi validation before this final update: 441 entities, 100 cards, successful backup/update/verification. Final update requires live retest.
