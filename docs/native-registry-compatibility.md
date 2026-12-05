# Native Device Registry Compatibility

Home Assistant changed the public device registry
collection interface in 2026.

Modern collections yield device entries directly.
Older mapping-based registries yield device identifiers.

Infrastructure NOC supports both collection models
without using deprecated mapping methods on modern
device registry collections.

The compatibility helper does not modify registry
entries or device identities.

Entity and area registry access remains unchanged.

## References

https://contributors.home-assistant.io/blog/2026/08/24/device-registry-follow-up-changes/

## Validation

Regression tests cover legacy mappings, modern
collections, compatibility shims, empty collections,
ordering and object identity preservation.

The current Home Assistant runtime must be validated
separately before production deployment.

The deprecated device registry mapping interface is
scheduled for removal in Home Assistant 2027.9.
