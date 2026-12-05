# Infrastructure Intelligence Dashboard

**See. Understand. Act.**

The dashboard presents existing diagnostic provider entities
through standard Home Assistant Lovelace cards.

## Overview

The compact overview includes available infrastructure
correlation and Powerline intelligence indicators.

## Intelligence view

The detailed view includes all recognized diagnostic fields,
source age indicators and available provider recommendations.

## Live state behavior

Cards reference entity IDs. Their values are supplied by
Home Assistant at runtime, not captured during generation.

No new polling service, MQTT subscription, SDK or custom
frontend card dependency is introduced.

## Native and classic dashboards

Both paths use the shared dashboard engine.

The native registry adapter forwards stable unique IDs
and preserves intelligence cards while removing navigation
buttons that assume a stored dashboard URL.

## Interpretation

Unknown, unavailable and learning states are not confirmed
healthy conditions.

Discovery coverage is distinct from measurement freshness.

The correlation confirmation and full diagnostic evidence
contracts are not exposed by these cards unless equivalent
Home Assistant entities become available.

No new root-cause analysis or automatic remediation is
performed by Infrastructure NOC.
