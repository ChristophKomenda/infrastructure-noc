# Global Portability

**Universal by design. Configurable by choice.
Local by default.**

Infrastructure NOC is intended for independent
Home Assistant installations worldwide.

## Architecture principles

### Vendor independence

No hardware manufacturer or third-party monitoring
provider is a mandatory discovery prerequisite.

Provider-specific recognition is permitted for
documented optional diagnostic capabilities.

### Installation independence

Runtime discovery must not depend on the maintainer's
hostnames, private addresses, device IDs or local
infrastructure naming conventions.

The maintainer's installation is a validation
environment, not a product specification.

### Neutral defaults

Installation-specific exclusions must not be
hardcoded into the shared discovery engine.

Optional filters default to empty.

### Configurable discovery

Users control entity, section, integration platform
and normalized context exclusions.

Exclusions take precedence over inclusions.

### Backward compatibility

Existing configuration keys, provider identities
and dashboard paths remain supported unless an
explicit migration is documented.

Changes to discovery coverage must be disclosed.

### International environments

Device display names must not need to be English
when sufficient recognized metric identifiers exist.

Free-text classification and context matching
remain ASCII-oriented heuristics. Full multilingual
classification is not currently guaranteed.

### Privacy and security

Do not commit private installation inventories,
credentials or production configuration.

No automatic remediation, active network scanning
or privileged collector access is introduced.

## Release review

Every discovery change should consider:

- Generic Linux, Windows and network environments.
- Installations without optional providers.
- Existing provider compatibility.
- Neutral and explicitly configured filters.
- Missing metadata and empty installations.
- International device names.
- Local and remote Home Assistant deployment.

Synthetic tests do not establish physical compatibility
with every operating system or Home Assistant version.

Physical compatibility claims require runtime evidence.

## Community feedback

Portability improvements in v1.4.0-rc.2 were
motivated by feedback from @fidpa in issue #6.


## Semantic classification quality

Metric identity should take precedence over unrelated
infrastructure terminology inherited from contextual
metadata.

Recognized repository audience statistics must not
be classified as container runtime observations.

Explicitly named container CPU and memory metrics
take precedence over generic server classification.

Explicit diagnostic provider identities retain precedence.

Semantic safeguards must be platform-independent,
narrowly scoped and covered by positive and negative
regression tests.

Classification remains heuristic. Ambiguous metrics
may require additional review or user-defined filters.
