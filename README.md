# Infrastructure NOC


[![Open in Home Assistant](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ChristophKomenda&repository=infrastructure-noc&category=integration)

[![Native integration validation](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/native.yml/badge.svg)](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/native.yml)


**Discover. Monitor. Understand.**

Automatically discover and visualize Home Assistant infrastructure, homelab hosts, Docker containers, network devices and webservices with native Lovelace dashboards. No custom frontend cards or mandatory vendor integrations.

## Features

- Passive discovery from Home Assistant states and entity, device and area registries.
- Vendor-neutral heuristic classification into Server, Network, Webservices and Docker.
- Overview, device-grouped detail views and conditional incident indicators.
- Optional entity glob and section filters.
- Five-minute Linux systemd synchronization, change detection, backups and manual-edit protection.
- Local processing, no active network scans or telemetry from this tool.

## Native Home Assistant integration (recommended)

Home Assistant 2026.5 or newer is the intended minimum.

### Install through HACS / Marketplace

1. Open HACS (Marketplace on newer Home Assistant installations where available).
2. Search for **Infrastructure NOC**, open the integration and download it.
3. Restart Home Assistant.

If the integration is not yet listed, add the custom repository:

- Open HACS → three-dot menu → **Custom repositories**.
- Enter `https://github.com/ChristophKomenda/infrastructure-noc` and select **Integration**.
- Add the repository, search for Infrastructure NOC, download the desired release and restart Home Assistant.

Alternatively, copy `custom_components/infrastructure_noc` into the HA configuration directory's `custom_components` folder and restart Home Assistant.

### Set up the integration and dashboard

Go to **Settings → Devices & services → Add integration**, search for Infrastructure NOC and add it.

Register `/infrastructure_noc/strategy.js` as a JavaScript module in Settings > Dashboards > Resources (advanced mode may be necessary). Reload the browser, create a **new** admin-only dashboard and choose Infrastructure NOC under Community dashboards. If it is not shown, create a blank dashboard and use its raw configuration editor:

```yaml
strategy:
  type: custom:infrastructure-noc
```

The strategy generates views from current registries and states, with no external token or systemd timer. Registry changes regenerate the dashboard on supported HA versions; newly available states without registry changes may require reopening the dashboard. Use view tabs to navigate. Options on the integration allow comma-separated entity glob and section filters; reopen the dashboard after changing options. The native WebSocket endpoint is administrator-only. No stored Lovelace configuration is written by the integration. The standalone dashboard can remain active at its separate URL.

To remove the native integration, delete its strategy dashboard, remove the JavaScript resource, remove the integration entry and restart after removing the component files. Do not remove the standalone installation unless desired.

Native runtime and dashboard rendering were validated in v1.1.0 on Home Assistant Container 2026.11.1. Local brand images are included.

Discovery uses generic metric and device context instead of installation-specific platform or vendor rules. Existing entity and section filters are unchanged. Some entities previously excluded may now appear, and entities recognized only by product or platform name may no longer be discovered. Review the dashboard preview and adjust filters before applying an upgrade.

## Standalone CLI requirements and status

Python 3.10+, Home Assistant administrator long-lived access token, and network access to HA. Linux/systemd for automatic scheduling. The CLI may work on other platforms but synchronization uses Linux/POSIX file locks. Tested on Raspberry Pi 5 with Home Assistant Container; HAOS external-host installation, mobile UI and other environments still need validation. The standalone CLI is independent of the native integration. Neither is an official HA Core integration.

## Quick start

From the extracted release source directory:

```bash
bash install.sh
.venv/bin/python noc.py --url http://127.0.0.1:8123 --output preview.json
# Inspect preview locally before applying:
.venv/bin/python noc.py --url http://127.0.0.1:8123 --apply
.venv/bin/python noc_sync.py --adopt preview.json --apply
.venv/bin/python noc_sync.py --apply
```

Use the same URL for every invocation (set `HA_URL` or pass `--url`). The token is prompted without echo or supplied via `HA_TOKEN`. Use HTTPS for non-loopback connections on untrusted networks. Dashboard path defaults to `infrastructure-noc-preview`; creation refuses existing dashboards. The installer does not create or adopt dashboards automatically.

## Filters

Copy `config.example.json` to `config.local.json` and edit it, or specify `--config /path/to/file.json` or `NOC_CONFIG`. Both generator and sync use the same local default file. Empty include lists allow all discovered items. Exclusions take precedence. Includes narrow heuristic results, not force discovery of unrelated entities. Section names are case-sensitive; entity patterns use shell-style globs. Invalid config fails closed. An empty result cannot overwrite the dashboard.

```json
{"exclude_entities":["sensor.*_debug"],"exclude_sections":[],"include_entities":[],"include_sections":[]}
```

## Automatic synchronization

On the HA host with localhost access, after creating and adopting the default dashboard, run `bash install.sh --systemd`. This refuses an existing service or credential directory. It stores a dedicated admin token in a root-only file and uses systemd LoadCredential. It runs under your normal Linux account. For remote HA or custom dashboard paths, configure the service yourself. Inspect with `systemctl list-timers infrastructure-noc.timer` and `journalctl -u infrastructure-noc.service`.

Existing deployments: extract the new package into a separate directory and run `bash upgrade-existing.sh /path/to/current/install`. This stops the timer and service, backs up source, copies only release files, runs tests and a dry run. Review before restarting the service and timer. It leaves local filter configuration, credentials, virtualenv and adoption state intact.

## Safety and limitations

Dashboard sync requires explicit adoption of an exact matching preview. It skips unchanged configurations, refuses external edits, saves a local backup before replacing, and verifies the saved configuration. Home Assistant does not offer atomic compare-and-swap here; avoid editing while synchronization runs. Failed writes or verification may require manual recovery. Stop the timer before restoring or editing. Backup format and restore command: `noc.py --path infrastructure-noc-preview --restore /path/to/backup.json --apply --replace`; after restoration the existing ownership baseline may differ, so inspect manually before resuming sync. No automatic root-cause analysis or network topology discovery. Incident cards cover recognized problem/safety, connectivity and HTTP indicators; an empty view is not proof of health. Other unavailable metrics stay in detail views. Discovery is heuristic.

## Uninstall

`bash uninstall.sh --confirm` removes the systemd units and local credential file. It intentionally retains the dashboard, source, state and backups. Delete the dashboard through HA Settings if desired and revoke the dedicated token in your HA profile.

## Development and publication

`python -m unittest discover -s tests -v`. CI runs the test matrix, shell syntax checks and dependency audit; a manual workflow produces a ZIP and SHA256 checksum. `bash prepare-repo.sh` copies only allowlisted source into a separate directory and stages it for review. Never publish local previews, tokens, state or backups. See RELEASE_CHECKLIST.md before tagging a stable release.

MIT licensed. [Support development](https://github.com/sponsors/ChristophKomenda).
