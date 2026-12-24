# v1.4.0-rc.3 HACS Review & Portable Discovery

- [x] Review fix PR #17 merged and main CI passed.
- [x] Vendor-neutral discovery and configurable filter regression covered.
- [x] CLI and manifest version consistency, source review and local tests.
- [ ] Final release branch CI (Python matrix, HACS, Hassfest, strategy).
- [ ] Candidate package and SHA256 checksum verified.
- [ ] Release PR merged and post-merge CI passed.
- [ ] Candidate published and HACS review re-requested after publication.

This candidate does not satisfy all stable release gates.
Clean native Home Assistant setup/options flow, browser rendering,
live discovery comparison, physical compatibility and real upgrade
validation remain outstanding. Do not promote it to stable based on
synthetic tests alone.

# v1.4.0-rc.2 Global Portability

- [x] Static baseline portability audit executed.
- [x] Installation-specific exclusion block removed.
- [x] Neutral optional filters implemented.
- [x] Existing filter configuration supported.
- [x] Portability policy documented.
- [x] Synthetic portability regression passed.
- [ ] Final source audit and classification.
- [ ] GitHub CI, HACS and Hassfest.
- [ ] Live default versus legacy discovery comparison.
- [ ] Review newly discovered entities for false positives.
- [ ] Native options runtime validation.
- [ ] Release artifacts verified.
- [ ] Release candidate published.

# v1.4.0-rc.1 Security Observability

- [x] 153 Python regression tests passed.
- [x] Feature CI: 12 checks passed.
- [x] HACS and Hassfest validation passed.
- [x] Two physical Linux collectors discovered.
- [x] All 38 raw firewall metrics resolved.
- [x] Actual boolean state encoding verified.
- [x] All 612 dashboard entity references resolved.
- [x] Nine dashboard views generated.
- [x] Separate review dashboard saved and verified.
- [x] Existing dashboard registry entries preserved.
- [x] Production service health verified.
- [ ] Final release commit CI.
- [ ] Release archive validation.
- [ ] Native integration runtime.
- [ ] Browser rendering.
- [ ] MQTT expiry transitions.
- [ ] Optional native security summary runtime.
- [ ] Existing installation upgrade runtime.
- [ ] Stable release publication.

See [validation evidence](docs/security-validation-v140.md).

# v1.3.0-rc.2 maintenance release

- [x] Device registry deprecation identified in HA 2026.12.0.
- [x] Modern and legacy collection models covered by tests.
- [x] 135 regression tests passed on compatibility branch.
- [ ] Release PR CI and archive validation.
- [ ] Native runtime validation on HA 2026.12.0.
- [ ] Verify deprecated mapping warning no longer appears.
- [ ] Verify native resource registration and WebSocket readiness.
- [ ] Verify all diagnostic fields and existing registry identities.
- [ ] Older Home Assistant runtime validation.
- [ ] Long-term production validation.

# v1.3.0-rc.1 Intelligence Dashboard

## Release candidate evidence

- [x] Feature PRs merged.
- [x] 124 Python regression tests passed at feature freeze.
- [x] JavaScript strategy tests passed.
- [x] Both live diagnostic providers discovered.
- [x] All 16 diagnostic fields resolved.
- [x] All 558 live entity references resolved.
- [x] Existing six dashboard view paths preserved.
- [x] Separate eight-view review dashboard saved.
- [x] Three existing dashboard configurations preserved.
- [ ] Release PR CI and release package validation.
- [ ] Updated native integration runtime validation.
- [ ] Browser rendering across desktop and mobile.
- [ ] Classic synchronization upgrade and ownership validation.
- [ ] Clean installation and long-term validation.

Release-candidate publication does not imply completion
of the remaining stable release gates.

The native integration is HACS-validated as a custom
integration. Default catalog inclusion remains unconfirmed.

# Stable release gates

- [ ] Final source update on existing Pi, dry-run, unchanged reconciliation and timer verification.
- [ ] Exercise filters with a nonempty result and empty-result protection on preview only.
- [ ] Visually review desktop/mobile, light/dark, all views and incident states.
- [ ] Clean installation and uninstall on a disposable Linux system; verify retained dashboard/backups.
- [ ] Test remote HTTPS / external HAOS host before claiming compatibility.
- [ ] Review license, dependency audit and source-only Git staging; inspect secrets and private identifiers.
- [ ] Private GitHub repo, CI and package workflow pass; review checksum and artifact.
- [ ] Publish repository and stable v1.0.0 only after maintainer approval and applicable gates pass.

Historical CLI-only releases did not require HACS.

## Native 1.1.0 gates

- [ ] Native integration setup, unload, duplicate entry and options tested on HA.
- [ ] Admin dashboard generation and non-admin denial verified.
- [ ] Resource loading, mobile UI and registry regeneration verified.
- [ ] Clean HAOS install and HACS/Marketplace custom repository installation verified.
- [ ] Hassfest and HACS validation pass; brands accepted for default catalog inclusion.
- [ ] Standalone regression and release assets verified.
