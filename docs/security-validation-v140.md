# Infrastructure NOC v1.4.0 Security Validation

Validation performed on December 11, 2026.

## Local and CI validation

- 153/153 Python regression tests passed.
- 12/12 GitHub CI checks passed.
- HACS validation passed.
- Hassfest validation passed.
- JavaScript strategy validation passed.

## Physical infrastructure

Validated against existing Home Assistant Container
infrastructure with two Raspberry Pi Linux hosts.

| Metric | Result |
| --- | ---: |
| Home Assistant states | 1520 |
| Registry entities | 1797 |
| Registry devices | 135 |
| Discovered infrastructure entities | 612 |
| Supported provider types detected | 3 |
| Firewall collectors | 2 |
| Raw firewall metrics | 38/38 |
| Missing firewall fields | 0 |
| Ambiguous firewall fields | 0 |
| Missing dashboard references | 0 |
| Generated dashboard views | 9 |
| Configured top-level cards | 167 |

## Security observations

Both collectors reported complete observations.

- Firewall active.
- Firewall autostart enabled.
- Selected SSH authentication settings disabled.
- No observed configuration drift.
- Docker exposure review required.

Docker review is advisory and does not establish
a confirmed vulnerability.

## Dashboard persistence

A separate administrator-only review dashboard
was successfully created and saved.

Its configuration was read back and verified.

Existing dashboard registry entries remained unchanged.

The production synchronization service reported
successful execution.

## Validation boundaries

The following remain separate validation gates:

- Native integration installation and runtime.
- Browser rendering across devices and themes.
- Actual MQTT expiry transitions.
- Optional native security summary runtime.
- Existing CLI installation upgrade execution.
- Clean installation and uninstall.
- Long-term operation.

No production integration was upgraded.
No Home Assistant restart was performed.
No firewall rules were modified.

Release candidate publication does not imply
that all stable release gates are complete.
