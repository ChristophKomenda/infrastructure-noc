# Infrastructure Intelligence Discovery

See. Understand. Act.

Infrastructure NOC recognizes diagnostic entities
from existing infrastructure monitoring providers.

No additional MQTT connection, SDK or collector is
required.

## Supported providers

- Infrastructure HA Monitor correlation entities.
- Powerline2MQTT intelligence entities.

## Identity-based discovery

The discovery engine recognizes known MQTT unique IDs
and validates the expected entity domains.

Renaming entities does not change their diagnostic roles.

Disabled and hidden entities remain excluded.

Multiple Powerline collectors remain independent.

Unknown or ambiguous identities are not guessed.

## State semantics

Discovering an entity does not establish that its
measurement is fresh or that its infrastructure is healthy.

Learning, unknown and unavailable remain distinct states.

This foundation does not introduce new health classifications
or perform cross-provider root-cause analysis.

## Compatibility

The native dashboard and CLI share the same discovery engine.

Existing Server, Network, Webservices and Docker sections
remain supported.

Existing discovery filters continue to apply.

This development stage does not add a new dashboard view.
