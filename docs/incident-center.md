# Prioritized Incident Center

**See. Understand. Act.**

Infrastructure NOC presents existing provider diagnostics
in a consistent priority order.

## Presentation priorities

| Priority | Meaning |
| --- | --- |
| P1 | Critical infrastructure classification |
| P2 | Degraded or suspected conditions |
| P3 | Observation unavailable |
| Information | Adaptive baseline learning |

These priorities are display guidance. They do not
replace provider classifications.

## Live conditions

Standard Lovelace conditional cards reference existing
Home Assistant entity states.

Dashboard generation does not capture current health
as a persistent value.

Powerline problem and learning cards require fresh
diagnostic observations.

Unavailable data remains separate from observed problems.

## Recommendations

Cards provide relevant next checks and display available
provider recommendation entities.

No network configuration, device settings or automatic
remediation actions are performed.

## Compatibility

Generic HTTP, connectivity and problem indicators remain
available.

A Powerline problem indicator is not duplicated when its
provider health and freshness entities are discovered.

Incomplete provider mappings retain generic fallbacks
where available.

## Limitations

Correlation confirmation is not inferred from entity
names or state labels.

A critical classification does not establish a physical
root cause.

Missing cards or an empty incident view do not guarantee
healthy infrastructure.

Native Home Assistant frontend rendering must be validated
separately from generated configuration tests.
