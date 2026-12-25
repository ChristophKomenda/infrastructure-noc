# v1.1.1 HACS maintenance candidate

- [x] Minimal source backport from v1.1.0 with no v1.2–v1.4 feature changes.
- [x] CLI and manifest version aligned; documentation and regression coverage updated.
- [ ] Maintenance branch CI, HACS and Hassfest pass.
- [ ] Verify candidate package and checksum.
- [ ] Validate native HACS install, options and upgrade in an isolated Home Assistant environment.
- [ ] Publish only after explicit maintainer approval; update HACS submission links and request review.

Historical validation does not establish runtime compatibility of this candidate.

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
