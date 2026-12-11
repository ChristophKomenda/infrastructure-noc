# Security Observability

Infrastructure NOC v1.4.0 introduces optional passive
Linux Firewall Monitor support.

## Supported sources

- All 19 existing MQTT Discovery metrics per collector.
- Optional native security summary sensor.
- Independent multi-host collector identities.
- Stable identity-based discovery.
- Renamed Home Assistant entities.

## Dashboard

- Dedicated Security view.
- Shared Intelligence provider presentation.
- Live prioritized Incident Center observations.
- Security-specific discovery filters.

## Interpretation

- P2: Configuration review and observed drift.
- P3: Incomplete or unavailable observations.
- Information: Advisory SSH and Docker review.

No findings does not certify host security.

UFW inactivity does not prove that all packet filtering
is disabled. Docker exposure observations are heuristic.
SSH observations do not cover every effective Match context.

## Safety boundaries

Infrastructure NOC does not:

- Modify firewall rules.
- Execute privileged collector commands.
- Establish additional MQTT connections.
- Automatically remediate security findings.
- Certify security or detect all vulnerabilities.

The Firewall Monitor remains an optional provider.

## Release validation

Stable publication requires:

- Physical multi-host validation.
- Actual MQTT state encoding verification.
- Telemetry expiry tests.
- Native Home Assistant frontend rendering.
- CI, HACS and Hassfest validation.
