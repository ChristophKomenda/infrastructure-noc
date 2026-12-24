# v1.4.0-rc.3 - HACS Review & Portable Discovery

## Changed

- Remove hard-coded platform allowlists and vendor-name heuristics from
  generic discovery; classify supported infrastructure metrics by their
  semantic identity and device context instead.
- Keep registry platform/context metadata for explicit user filters;
  preserve supported diagnostic provider identities and shared native/CLI
  discovery.
- Put Marketplace/HACS installation first in the README, including
  catalog search, custom repository fallback, restart, integration setup
  and dashboard creation.
- Remove stale readiness statements and document discovery coverage changes.
- Add regression coverage for platform independence, vendor neutrality
  and configurable exclusions.

## Compatibility

Existing discovery configuration keys and defaults are unchanged.
Entities recognized solely by platform or vendor name may no longer be
discovered; review generated dashboards before applying an upgrade.
No automatic migration or production deployment is performed.

## Validation scope

PR #17 passed 198 Python regression tests and all branch, PR and main
CI jobs, including HACS and Hassfest. Release-branch validation and
package verification are separate gates.

This is a release candidate, not a promotion to stable. New live native
runtime, dashboard rendering, upgrade and broader hardware compatibility
testing remains outstanding.

Addresses HACS review feedback in hacs/default#15895.

# v1.4.0-rc.2 - Global Portability

- Prevent recognized repository audience statistics
  from becoming infrastructure runtime observations.
- Prioritize explicit container resource metrics over
  generic server resource classification.
- Extend positive and negative semantic regression tests.

- Remove installation-specific discovery exclusions.
- Introduce neutral, optional platform and context filters.
- Preserve existing entity and section filter semantics.
- Extend native English and German filter options.
- Add installation-independent regression scenarios.
- Establish permanent portability architecture principles.
- Document optional legacy exclusion migration.

Existing configurations remain valid.
Additional entities may be discovered after upgrading.

Full multilingual free-text classification and
cross-platform runtime compatibility remain limitations.

Closes #6.

Thanks to @fidpa for the constructive community feedback.

# v1.3.0-rc.2 - 2026-12-05

## 1.4.0-rc.1 - Security Observability

- Optional Linux Firewall Monitor provider discovery.
- Support for all 19 raw collector metrics.
- IPv4 and IPv6 identity recognition.
- Dedicated Security dashboard.
- Multi-host Intelligence presentation.
- Prioritized security observations.
- Security discovery filters.
- Regression tests and documentation.
- No firewall rule changes or automatic remediation.

Stable publication remains subject to runtime validation.


## Native Compatibility & Reliability

### Fixed

- Support modern Home Assistant device registry collections.
- Avoid deprecated device registry mapping methods.
- Retain compatibility with legacy mapping-based registries.
- Include registry compatibility documentation in packaging.

### Validation

- 11 additional registry compatibility tests.
- 135 total Python regression tests.
- JavaScript strategy validation.
- Python compilation and dependency checks.

### Compatibility

Home Assistant 2026.12.0 reports deprecated device registry
mapping access. The deprecated interface is scheduled for
removal in Home Assistant 2027.9.

The compatibility implementation does not modify existing
registry identities, dashboard configuration or discovery
filters.

### Release candidate limitations

- Actual native runtime validation remains pending.
- Older Home Assistant runtime compatibility remains pending.
- Deployment readiness improvements are validated separately.
- No new dashboard features or diagnostic classifications.
- No automatic production deployment.

# v1.3.0-rc.1 - 2026-12-05

## Intelligence Dashboard

**See. Understand. Act.**

### Added

- Stable registry identity-based diagnostic discovery.
- Infrastructure HA Monitor correlation entity support.
- Powerline2MQTT intelligence entity support.
- Independent grouping of multiple Powerline collectors.
- Live intelligence overview and dedicated detail view.
- Missing and ambiguous diagnostic field indicators.
- Prioritized conditional incident cards.
- Freshness-aware Powerline problem presentation.
- Separate adaptive baseline learning presentation.
- Context-specific next checks and provider recommendations.
- 79 additional Python regression test methods.
- Intelligence documentation and release validation evidence.

### Fixed

- Native discovery now forwards registry unique IDs.
- Native strategy preserves intelligence overview cards.
- Duplicate generic Powerline problem indicators avoided.
- Upgrade and source packaging include intelligence modules.

### Validated

- 124 Python regression tests.
- JavaScript strategy tests.
- 558 live infrastructure entity references.
- Both supported diagnostic providers.
- All 16 expected diagnostic fields.
- Eight generated dashboard views.
- Existing six dashboard view paths preserved.
- Separate review dashboard successfully saved.
- Three existing dashboard configurations preserved.

### Release candidate limitations

- Updated native integration runtime validation pending.
- Cross-device browser rendering validation pending.
- Clean installation and long-term validation pending.
- No direct consumption of full MQTT diagnostic contracts.
- No new root-cause analysis or automatic remediation.
- Production upgrades are performed separately.

# v1.2.0-beta.1 - 2026-12-01

## Added

- Dedicated WAN Resilience dashboard view.
- Automatic WAN monitoring entity discovery.
- Registered device and multi-node grouping.
- WAN quality and provider health visibility.
- Historical route-change SLA sensor visibility.
- Overview navigation.
- 12 new regression test methods.

## Improved

- WAN HTTP timing remains network telemetry.
- Unknown backup values do not create false outages.
- Hidden and disabled entity handling.
- Duplicate entity protection.
- Shared native and CLI dashboard engine.

## Beta limitations

- Live Home Assistant UI validation remains pending.
- Production deployment remains separate.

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
