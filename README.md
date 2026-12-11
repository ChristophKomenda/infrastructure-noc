<p align="center">
  <img src="custom_components/infrastructure_noc/brand/icon.png" width="96" alt="Infrastructure NOC network monitoring icon">
</p>

# Infrastructure NOC — Intelligent Infrastructure Monitoring Dashboard for Home Assistant

**See. Understand. Act.**

**Local by design. Clarity before action.**

Infrastructure NOC is an open-source, self-hosted
Network Operations Center (NOC) for Home Assistant.

Automatically organize existing infrastructure monitoring
entities, understand reported diagnostic conditions and
identify relevant next steps without building every
dashboard card yourself.

- **See:** Discover servers, networks, Docker containers
  and webservices automatically.
- **Understand:** Review live infrastructure health,
  provider diagnostics and observation freshness.
- **Act:** Focus on prioritized incidents and relevant
  recommendations.

Built for Home Assistant users, homelab operators,
Raspberry Pi environments and self-hosted infrastructure.

No additional monitoring broker, SDK, cloud account or
custom frontend card dependency is introduced by the NOC.

[![Release](https://img.shields.io/github/v/release/ChristophKomenda/infrastructure-noc)](https://github.com/ChristophKomenda/infrastructure-noc/releases/latest) [![Native validation](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/native.yml/badge.svg)](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/native.yml) [![CLI validation](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/validate.yml/badge.svg)](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/validate.yml) [![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**[Get started](#installation) · [Download](https://github.com/ChristophKomenda/infrastructure-noc/releases/latest) · [Features](#features) · [Report an issue](https://github.com/ChristophKomenda/infrastructure-noc/issues) · [Support development](https://github.com/sponsors/ChristophKomenda)**

> Native Home Assistant integration available since v1.1.0. HACS validation passes; default catalog inclusion and clean catalog installation are not yet confirmed.

<!-- ux-guided-entry -->
## Choose your starting point

- **Existing monitoring entities:** [Installation](#installation).
- **Preview before changing anything:** [Standalone CLI](#standalone-cli).
- **Need monitoring data first:** [Related monitoring projects](#related-monitoring-projects).

**First success:** Check that generated views contain the expected devices and metrics. Review discovery filters and [privacy, safety and limitations](#privacy-safety-and-limitations) before applying changes.

## Security Observability

[Explore v1.4.0-rc.1](https://github.com/ChristophKomenda/infrastructure-noc/releases/tag/v1.4.0-rc.1)

**Physical multi-host discovery validated.**

| Validation metric | Result |
| --- | ---: |
| Physical Linux collectors | 2 |
| Firewall metrics resolved | 38/38 |
| Discovered infrastructure entities | 612 |
| Generated dashboard views | 9 |
| Missing entity references | 0 |
| Python regression tests | 153/153 |

[Detailed validation and limitations](docs/security-validation-v140.md)


**Understand infrastructure security posture without
changing firewall rules.**

The v1.4.0 release candidate introduces optional
[Linux Firewall Monitor](https://github.com/ChristophKomenda/linux-firewall-monitor)
support.

- All 19 raw metrics per Linux collector.
- Dedicated Security dashboard.
- Stable multi-host discovery.
- Intelligence and Incident Center integration.
- Configuration drift and telemetry observations.
- Advisory Docker and SSH review.

No new privileged NOC access or automatic remediation.

[Security Observability documentation](docs/security-observability.md)

## Infrastructure Intelligence

Infrastructure NOC v1.3 introduces a shared intelligence
presentation layer for supported monitoring providers.

| Provider | Diagnostic capabilities |
| --- | --- |
| Infrastructure HA Monitor | Distributed infrastructure classifications, agent status and snapshot age |
| Linux Firewall Monitor | Selected security configuration observations and baseline drift |
| Powerline2MQTT | Adaptive link assessment, suspected degradation, adapter stability and recommendations |

Supported diagnostic entities are identified through
stable MQTT registry identities rather than their
display names.

Renamed entities remain recognizable. Unknown, unavailable
and learning states remain distinct from healthy conditions.

The NOC presents existing provider assessments. It does
not independently establish root causes or perform
automatic remediation.

[Explore Intelligence Discovery](docs/intelligence-discovery.md)
· [Intelligence Dashboard](docs/intelligence-dashboard.md)
· [Incident Center](docs/incident-center.md)

## Why Infrastructure NOC?

As a homelab grows, maintaining dashboards manually becomes repetitive. Infrastructure NOC turns existing Home Assistant monitoring data into a structured Network Operations Center (NOC), grouping metrics by device, area and technical category.

- **Discover:** Find relevant entities already available in Home Assistant.
- **Monitor:** View servers, networks, Docker containers and webservices in dedicated tabs.
- **Understand:** Focus on recognized incident indicators instead of searching through every sensor.

No mandatory vendor integrations, custom frontend cards or active network scans. The native integration needs no external access token, separate Python environment or systemd timer.

## Features

| View | What you can monitor, when corresponding entities exist |
| --- | --- |
| Overview | Discovery summary, live provider health and navigation |
| Intelligence | Diagnostic classifications, observation quality and available recommendations |
| Server | CPU, memory, storage, temperature and host diagnostics |
| Network | Connectivity, WAN failover, DNS, latency and Powerline metrics |
| Webservices | HTTP status, response times and certificate indicators |
| Docker | Container state, restart counts and related metrics |
| WAN Resilience | WAN quality, failover history and provider health |
| Security | Selected firewall, SSH, Docker and configuration drift indicators |
| Incidents | Prioritized provider diagnostics and existing problem, connectivity and HTTP indicators |

Discovery uses Home Assistant states and entity, device and area registries. Integration-aware heuristic classification and optional filters help reduce irrelevant information. Native views regenerate when the strategy runs; live entity states update through Home Assistant.

## Prioritized Incident Center

Focus on the relevant observation before investigating
individual measurements.

| Priority | Interpretation |
| --- | --- |
| P1 | Critical infrastructure classification |
| P2 | Degraded or suspected conditions |
| P3 | Observation unavailable |
| Information | Learning and advisory information |

Powerline problem and learning cards require fresh
diagnostic observations. Learning is not presented as
a confirmed problem.

Generic incident indicators remain available.

Priorities are presentation guidance, not new technical
diagnoses. An empty incident view is not a complete
infrastructure health guarantee.

## Real-world validation

### v1.3.0-rc.2

Native device registry compatibility maintenance release.

- Supports modern Home Assistant device collections.
- Retains legacy mapping compatibility.
- Avoids deprecated device registry mapping methods.
- 135 Python regression tests.
- No changes to discovery or dashboard presentation.

Runtime validation on Home Assistant 2026.12.0 and
older supported releases remains a separate release gate.

[Native registry compatibility](docs/native-registry-compatibility.md)

### v1.3.0-rc.1

Validated against the maintainer's live Raspberry Pi 5
and Home Assistant Container infrastructure.

| Validation metric | Result |
| --- | ---: |
| Home Assistant states evaluated | 1,454 |
| Registry entities | 1,724 |
| Registry devices | 134 |
| Automatically discovered infrastructure entities | 558 |
| Recognized intelligence providers | 2 |
| Resolved diagnostic fields | 16 / 16 |
| Missing entity references | 0 |
| Generated dashboard views | 8 |
| Existing dashboard view paths preserved | 6 / 6 |
| Configured top-level cards | 144 |
| Conditional incident cards | 53 |
| Python regression tests | 124 / 124 |

The candidate configuration was successfully saved into
a separate Home Assistant review dashboard. All three
existing NOC dashboard configurations remained unchanged
during validation.

These are installation-specific validation results,
not universal performance benchmarks.

Browser rendering across devices and themes, updated
native integration runtime, clean installation and
long-term operation remain release-candidate gates.

### Earlier releases

Tested on Raspberry Pi 5 with Home Assistant Container 2026.11.1. In the maintainer's installation, 1,337 HA states were evaluated and 441 infrastructure entities discovered after classification improvements. The standalone dashboard decreased from 517 to 100 cards (80.7% fewer); incident cards decreased from 456 to 47 (89.7% fewer). The native API generated six views and 95 cards. These are installation-specific results, not measured rendering-speed gains or universal benchmarks.

v1.1.0 passed 33 Python unit tests, JavaScript strategy tests, Hassfest and HACS validation without exclusions. Native dashboard rendering was checked in the maintainer's browser. Options flow, clean HACS/Marketplace installation and HAOS runtime still need practical validation.

## Installation

The Intelligence Dashboard is currently available as
a release candidate.

For v1.3 features, explicitly select
[v1.3.0-rc.2](https://github.com/ChristophKomenda/infrastructure-noc/releases/tag/v1.3.0-rc.2).
Prereleases may need to be enabled in your installation
interface.

Existing stable releases remain available.


### Choose your installation method

| | Native integration (recommended for most HA users) | Standalone CLI |
| --- | --- | --- |
| Requirements | Home Assistant 2026.5+ (intended minimum; tested on 2026.11.1) | Python 3.10+, HA admin token |
| Dashboard | Native strategy, generated on demand | Stored Lovelace configuration |
| Discovery refresh | Strategy regeneration | Manual or Linux systemd sync |
| Filters | Integration options | JSON file |

### Native integration

**1. Install the integration**

[![Open in Home Assistant](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ChristophKomenda&repository=infrastructure-noc&category=integration)

Use the Marketplace custom repository mechanism where available, or add `https://github.com/ChristophKomenda/infrastructure-noc` as a custom repository of category Integration in HACS. Select v1.1.0 or later and install. The badge is a shortcut to add a custom repository, not a claim of default catalog listing.

Alternatively, download the [latest release](https://github.com/ChristophKomenda/infrastructure-noc/releases/latest), extract it, and copy `custom_components/infrastructure_noc` into your HA configuration directory's `custom_components` folder. Restart Home Assistant after installation.

**2. Add Infrastructure NOC**

Go to **Settings → Devices & services → Add integration**, search for Infrastructure NOC and complete setup.

**3. Register the dashboard resource**

In **Settings → Dashboards → Resources**, add `/infrastructure_noc/strategy.js` as a JavaScript module. Advanced mode may be necessary. Reload the browser.

**4. Create your dashboard**

Create a new administrator-only dashboard and choose Infrastructure NOC under Community dashboards if available. Otherwise, create a blank dashboard and enter this in its raw configuration editor:

```yaml
strategy:
  type: custom:infrastructure-noc
```

Open the dashboard and use its view tabs. No external token or timer is required. Keep any existing standalone dashboard at a different URL.

### Configure discovery filters

Open the integration's options in Devices & services. Enter comma-separated entity glob patterns or section names. For example, include sections `Server, Docker` or exclude entities matching `sensor.*_debug`. Empty includes allow all discovered items. Exclusions win; includes narrow heuristic results rather than forcing unrelated entities into discovery. Section names are case-sensitive. Reopen the dashboard after changing options.

### Standalone CLI

<details>
<summary>Install, configure and synchronize the standalone dashboard</summary>

Python 3.10+, network access to HA and a Home Assistant administrator long-lived access token are required. Linux/systemd is needed for automatic scheduling; synchronization uses POSIX file locks.

From the extracted release source directory:

```bash
bash install.sh
.venv/bin/python noc.py --url http://127.0.0.1:8123 --output preview.json
# Inspect the preview locally before applying.
.venv/bin/python noc.py --url http://127.0.0.1:8123 --apply
.venv/bin/python noc_sync.py --adopt preview.json --apply
.venv/bin/python noc_sync.py --apply
```

Use the same URL for every invocation (set `HA_URL` or pass `--url`). The token is prompted without echo or supplied via `HA_TOKEN`. Use HTTPS for non-loopback connections on untrusted networks. The default dashboard path is `infrastructure-noc-preview`. Creation refuses existing dashboards. The installer does not create or adopt dashboards automatically.

Copy `config.example.json` to `config.local.json`, or specify `--config /path/to/file.json` or `NOC_CONFIG`. Both generator and sync use the same local default file:

```json
{"exclude_entities":["sensor.*_debug"],"exclude_sections":[],"include_entities":[],"include_sections":[]}
```

Invalid config fails closed. Empty discovery cannot overwrite the dashboard.

After creating and adopting the default dashboard on a Linux HA host with localhost access, enable five-minute synchronization:

```bash
bash install.sh --systemd
systemctl list-timers infrastructure-noc.timer
journalctl -u infrastructure-noc.service
```

The installer refuses existing service or credential directories. It stores a dedicated admin token in a root-only file using systemd LoadCredential and runs under your normal Linux account. For remote HA or custom dashboard paths, configure the service yourself.

To upgrade an existing installation, extract the new package into a separate directory and run `bash upgrade-existing.sh /path/to/current/install`. This stops the timer and service, backs up source, copies release files, runs tests and a dry run. Review before restarting the service and timer. Local filters, credentials, virtualenv and adoption state are retained.

</details>

## How it works

```mermaid
flowchart TD
  A[Existing Home Assistant monitoring integrations] --> B[States and registries]
  B --> C[Shared discovery and classification engine]
  C --> D[Optional filters]
  D --> E[Native dashboard strategy]
  D --> F[Standalone dashboard generator]
  E --> G[Infrastructure NOC views]
  F --> G
```

## Privacy, safety and limitations

The integration processes data locally and does not perform active network scans or send telemetry. The native WebSocket endpoint is administrator-only and the integration does not write stored Lovelace configuration. Keep the strategy dashboard admin-only.

Discovery is heuristic and requires existing monitoring entities. It does not collect host metrics directly, discover physical network topology or perform automatic root-cause analysis. Incident indicators are not a complete health guarantee. Other unavailable metrics remain visible in detail views. Newly available states without registry changes may require reopening the dashboard.

The standalone sync requires explicit adoption of an exact matching preview. It skips unchanged configurations, refuses external edits, saves a local backup before replacing and verifies the result. HA does not provide atomic compare-and-swap here; avoid concurrent editing. Failed writes or verification may require manual recovery. Stop the timer before restoring or editing. Restore with `.venv/bin/python noc.py --path infrastructure-noc-preview --restore /path/to/backup.json --apply --replace`; inspect the ownership baseline before resuming synchronization.

## Frequently asked questions

**Does Infrastructure NOC replace Grafana or Uptime Kuma?** No. It organizes monitoring entities already exposed to Home Assistant and can complement dedicated monitoring tools.

**Can I monitor multiple Raspberry Pis, Windows PCs or Docker hosts?** Yes, if their monitoring integrations expose suitable entities in HA. No specific hardware is required.

**Is Infrastructure NOC available in HACS?** The repository is HACS-validated and packaged as a custom integration. Default catalog inclusion and clean installation via HACS/Marketplace remain unconfirmed.

**Why is my device missing?** Check that its monitoring entities exist, are enabled and visible, match discovery heuristics and are not excluded by filters. Reopen the dashboard after changes.

**Can I run native and standalone versions together?** Yes, use separate dashboard URLs. Native generation does not modify the standalone dashboard.

## Related monitoring projects

Optional integrations can provide additional monitoring entities for your Home Assistant infrastructure:

- [Infrastructure HA Monitor](https://github.com/ChristophKomenda/infrastructure-ha-monitor) — host and service monitoring.
- [Pironman 5 Home Assistant](https://github.com/ChristophKomenda/pironman5-homeassistant-container) — Raspberry Pi hardware diagnostics.
- [Powerline2MQTT](https://github.com/ChristophKomenda/powerline2mqtt) — Powerline network monitoring.
- [Windows2MQTT](https://github.com/ChristophKomenda/windows2mqtt) — Windows monitoring.
- [Bitcoin Node Monitor](https://github.com/ChristophKomenda/bitcoin-node-monitor) — Bitcoin node diagnostics.

These are optional, not dependencies.

## Uninstall

Native: delete the strategy dashboard, remove the JavaScript resource, remove the integration entry, remove the component files through your installation method and restart HA. Standalone: run `bash uninstall.sh --confirm` to remove systemd units and the local credential file. It retains dashboard, source, state and backups. Delete the dashboard through HA Settings if desired and revoke the dedicated token.

## Contributing and support

Feedback, compatibility reports and contributions are welcome. When reporting an issue, include HA version, installation type and sanitized logs; never share tokens, private entity inventories or backups.

Run `python -m unittest discover -s tests -v` and `node tests/test_strategy.cjs` for development checks. CI includes Python tests, shell syntax checks, dependency audit, Hassfest, HACS and strategy validation. A manual workflow produces a ZIP and SHA256 checksum. `bash prepare-repo.sh` stages allowlisted source; review before publishing. See [release checklist](RELEASE_CHECKLIST.md), [changelog](CHANGELOG.md) and [security policy](SECURITY.md).

If Infrastructure NOC saves you time, consider [starring the repository](https://github.com/ChristophKomenda/infrastructure-noc) or [supporting development through GitHub Sponsors](https://github.com/sponsors/ChristophKomenda).

## Intelligence interpretation and limitations

Infrastructure NOC does not consume the full versioned
MQTT diagnostic reports directly.

Correlation confirmation and detailed diagnostic evidence
are not inferred when corresponding Home Assistant
entities do not exist.

Discovery coverage is distinct from measurement
freshness. Powerline PHY estimates are not measured
application throughput.

No diagnostic action automatically changes network
configuration, hardware settings or Home Assistant
automations.

## License

[MIT](LICENSE). Community project, not an official Home Assistant Core integration.

## WAN Resilience

An additional dashboard view is generated when matching
WAN resilience monitoring entities are discovered.

Supported monitoring groups:

- Network Resilience
- WAN Quality
- WAN History
- WAN Provider Health

Entities are grouped by device, area and registered
device identity, preserving multi-node separation.

Both native Home Assistant and standalone CLI discovery
use the shared dashboard engine.

Missing backup measurements remain unknown and do not
automatically generate an outage incident.

Route-change SLA duration does not represent total
internet outage duration.

No direct failover control or API credentials are required.

The view respects existing discovery filters.
