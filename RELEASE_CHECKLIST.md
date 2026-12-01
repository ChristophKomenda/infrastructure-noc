# Stable release gates

- [ ] Final source update on existing Pi, dry-run, unchanged reconciliation and timer verification.
- [ ] Exercise filters with a nonempty result and empty-result protection on preview only.
- [ ] Visually review desktop/mobile, light/dark, all views and incident states.
- [ ] Clean installation and uninstall on a disposable Linux system; verify retained dashboard/backups.
- [ ] Test remote HTTPS / external HAOS host before claiming compatibility.
- [ ] Review license, dependency audit and source-only Git staging; inspect secrets and private identifiers.
- [ ] Private GitHub repo, CI and package workflow pass; review checksum and artifact.
- [ ] Publish repository and stable v1.0.0 only after maintainer approval and applicable gates pass.

HACS is not supported in this candidate and is not required for the CLI release.

## Native 1.1.0 gates

- [ ] Native integration setup, unload, duplicate entry and options tested on HA.
- [ ] Admin dashboard generation and non-admin denial verified.
- [ ] Resource loading, mobile UI and registry regeneration verified.
- [ ] Clean HAOS install and HACS/Marketplace custom repository installation verified.
- [ ] Hassfest and HACS validation pass; brands accepted for default catalog inclusion.
- [ ] Standalone regression and release assets verified.
