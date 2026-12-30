<!-- ux-global-portability-rc2 -->

# Infrastructure NOC

<img align="right" src="custom_components/infrastructure_noc/brand/icon.png" width="72" alt="Infrastructure NOC">

**Infrastructure & Security Observability for Home Assistant**

## Your infrastructure. One intelligent overview.

Automatically turn existing Home Assistant monitoring
entities into a **unified infrastructure and security
dashboard** — without building every card yourself.

**See what changed. Understand what matters.
Know what to check next.**

[![Open in HACS / Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ChristophKomenda&repository=infrastructure-noc&category=integration)

**Infrastructure NOC** is included in the [HACS default catalog](https://github.com/hacs/default/pull/15895). The native integration uses existing Home Assistant monitoring entities. Complete integration setup and create the dashboard after downloading.

[Installation & dashboard setup](#installation) · [Stable release](https://github.com/ChristophKomenda/infrastructure-noc/releases/latest) · [Global Portability previews](https://github.com/ChristophKomenda/infrastructure-noc/releases)

[![Stable release](https://img.shields.io/github/v/release/ChristophKomenda/infrastructure-noc?label=stable)](https://github.com/ChristophKomenda/infrastructure-noc/releases/latest)
[![Global Portability preview](https://img.shields.io/badge/Preview-v1.4.0--rc.3-555555)](https://github.com/ChristophKomenda/infrastructure-noc/releases)
[![Native validation](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/native.yml/badge.svg)](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/native.yml)
[![CLI validation](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/validate.yml/badge.svg)](https://github.com/ChristophKomenda/infrastructure-noc/actions/workflows/validate.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

| **622 entities** | **9 dashboard views** | **195/195 tests** |
| :---: | :---: | :---: |
| Discovered | Generated | Passed |

*Recorded RC.2 validation results from a real installation.
[Explore the evidence](#real-world-validation).*

**Universal by design. Configurable by choice. Local by default.**

No mandatory vendor integrations, cloud account
or custom frontend card dependency.

> **Release candidate:** v1.4.0-rc.3 — HACS Review & Portable Discovery
> builds on RC.2 with vendor-neutral discovery and clearer native installation.
> Select the candidate from [GitHub Releases](https://github.com/ChristophKomenda/infrastructure-noc/releases) when published; the stable channel is unchanged.

## Choose your starting point

| Your goal | Recommended next step |
| --- | --- |
| **Create my first NOC dashboard** | [Installation](#installation) |
| **Explore before applying changes** | [Standalone CLI](#standalone-cli) |
| **Monitor firewall and SSH observations** | [Security Observability](#security-observability) |
| **Understand diagnostic capabilities** | [Infrastructure Intelligence](#infrastructure-intelligence) |
| **Customize discovery for my installation** | [Discovery filters](#configure-discovery-filters) |
| **Add missing monitoring sources** | [Related monitoring projects](#related-monitoring-projects) |

**Your first success:** Open the generated dashboard
and verify that it contains the expected devices and metrics.
Review discovery filters before making further changes.

---

## Installation

### Native integration (recommended)

**1. Install through HACS / Marketplace**

1. Open HACS (Marketplace on Home Assistant 2026.11 and newer).
2. Search for **Infrastructure NOC**, open the integration and download it.
3. Restart Home Assistant.

The integration is included in the [HACS default catalog](https://github.com/hacs/default/pull/15895). If it is not visible after the catalog refreshes, add it as a custom repository:

- In HACS, open the three-dot menu → **Custom repositories**.
- Enter `https://github.com/ChristophKomenda/infrastructure-noc` and select category **Integration**.
- Add the repository, search for **Infrastructure NOC**, download the desired release and restart Home Assistant.

[![Open in Home Assistant](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=ChristophKomenda&repository=infrastructure-noc&category=integration)

The badge opens the integration repository in the Marketplace; no custom repository is normally required. Alternatively, download the selected version from [GitHub Releases](https://github.com/ChristophKomenda/infrastructure-noc/releases), extract it, copy `custom_components/infrastructure_noc` into your HA configuration directory's `custom_components` folder, and restart Home Assistant.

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

Open the dashboard and use its view tabs.

**First success:** Your existing monitoring entities appear in the relevant dashboard views.

No external token or timer is required. Keep any existing standalone dashboard at a different URL.

### Configure discovery filters

**Global Portability (introduced in v1.4.0-rc.2, refined in RC.3):**
Installation-specific exclusions are configurable,
not hardcoded.

New optional platform and context exclusions
default to empty.

Existing configurations remain supported.
Discovery coverage may change after upgrading. Entities identified only by a vendor or platform name are no longer automatically assigned to a section; recognizable infrastructure metrics remain discoverable.

[Filter reference and migration](docs/configurable-discovery.md)
· [Global Portability principles](PORTABILITY.md)


Open the integration's options in Devices & services. Enter comma-separated entity glob patterns, section names, platform glob patterns or context phrases. For example, include sections `Server, Docker` or exclude entities matching `sensor.*_debug`. Empty includes allow all discovered items. Exclusions win; includes narrow heuristic results rather than forcing unrelated entities into discovery. Section and platform names are case-sensitive; context phrases are normalized and case-insensitive. Reopen the dashboard after changing options.

### Release selection

Use the [latest stable release](https://github.com/ChristophKomenda/infrastructure-noc/releases/latest) for the stable channel, or enable prereleases to evaluate v1.4.0-rc.3 when available from [GitHub Releases](https://github.com/ChristophKomenda/infrastructure-noc/releases). See the [discovery configuration and migration guide](docs/configurable-discovery.md). Home Assistant 2026.5+ is the intended minimum; historical native testing used 2026.11.1.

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

## One dashboard. Nine perspectives.

Find the information you need without searching
through every individual monitoring entity.

| I want to understand... | Dashboard view |
| --- | --- |
| **My infrastructure at a glance** | Overview |
| **What reported observations mean** | Intelligence |
| **Host health and resource usage** | Server |
| **Network quality and connectivity** | Network |
| **Availability of websites and endpoints** | Webservices |
| **Container health and runtime** | Docker |
| **Firewall, SSH and configuration drift** | Security |
| **WAN quality and failover observations** | WAN Resilience |
| **Which observations need attention** | Incidents |

Views depend on the monitoring entities available
in your installation and the selected release.

Security Observability requires the v1.4.0 release
candidate or a later compatible version.

[Explore all technical features](#features)

## Infrastructure intelligence, connected.

Infrastructure NOC combines existing monitoring sources
through a shared discovery and presentation engine.

```mermaid
flowchart TD
    A["Infrastructure HA Monitor"] --> D["Home Assistant entities"]
    B["Powerline2MQTT"] --> D
    C["Linux Firewall Monitor"] --> D
    E["Other supported monitoring entities"] --> D
    D --> F["Infrastructure NOC"]
    F --> G["Intelligence"]
    F --> H["Security"]
    F --> I["Incident Center"]
```

**Independent monitoring providers.
One shared dashboard experience.**

The three specialized intelligence providers are optional.
Infrastructure NOC also recognizes other existing
Home Assistant monitoring entities.

No additional monitoring broker, SDK,
cloud account or custom frontend card dependency.

The NOC presents existing provider assessments.
It does not establish new root causes or perform
automatic remediation.

## Your setup. Your rules.

Infrastructure NOC is designed for independent
Home Assistant installations, not one particular
hardware configuration.

| Product principle | What it means for you |
| --- | --- |
| **Vendor independence** | No mandatory monitoring vendor |
| **Installation independence** | No dependency on the maintainer's personal infrastructure |
| **Neutral defaults** | All six discovery filters default to empty in RC.2 |
| **Configurable discovery** | Control entity, section, platform and context exclusions |
| **Semantic classification** | Improved separation of runtime metrics from unrelated statistics |
| **Backward compatibility** | Existing filter configurations remain valid |

**Your infrastructure determines your dashboard.**

Discovery remains heuristic and depends on the
monitoring entities available in Home Assistant.

Existing installations may discover additional
entities after upgrading from earlier releases. RC.3 may also omit entries that matched only a vendor or platform name.

[Global Portability principles](PORTABILITY.md) ·
[Discovery configuration and migration](docs/configurable-discovery.md)

## Security Observability

**Know when selected security configuration
observations change.**

Introduced in
[v1.4.0-rc.1](https://github.com/ChristophKomenda/infrastructure-noc/releases/tag/v1.4.0-rc.1)
and retained in subsequent release candidates.

Connect the optional
[Linux Firewall Monitor](https://github.com/ChristophKomenda/linux-firewall-monitor)
to bring existing security telemetry into your NOC.

| Your question | Available observation |
| --- | --- |
| Is UFW active? | Firewall status and startup configuration |
| Did selected settings change? | Configuration baseline drift |
| Does SSH need review? | Selected effective authentication settings |
| Does Docker exposure need review? | Published bindings and advisory indicators |
| Is the observation complete? | Collector status and entity availability |

**19 raw metrics per Linux collector.**
Stable multi-host identities, a dedicated Security view,
and shared Intelligence and Incident Center presentation.

No additional privileged NOC access,
firewall rule changes or automatic remediation.

> Security observations are advisory.
> No findings does not certify host security.

**[Explore Security Observability](docs/security-observability.md)** ·
[Validation evidence](docs/security-validation-v140.md)

## Why Infrastructure NOC?

As a homelab grows, maintaining dashboards manually becomes repetitive. Infrastructure NOC turns existing Home Assistant monitoring data into a structured Network Operations Center (NOC), grouping metrics by device, area and technical category.

- **Discover:** Find relevant entities already available in Home Assistant.
- **Monitor:** View servers, networks, Docker containers and webservices in dedicated tabs.
- **Understand:** Focus on recognized incident indicators instead of searching through every sensor.

No mandatory vendor integrations, custom frontend cards or active network scans. The native integration needs no external access token, separate Python environment or systemd timer.

## Is Infrastructure NOC right for you?

Infrastructure NOC is designed for:

- **Home Assistant users** with existing monitoring entities.
- **Homelab operators** managing multiple devices and services.
- **Raspberry Pi and Linux users** running self-hosted infrastructure.
- **Users who prefer local, modular monitoring** over another cloud service.

It complements tools such as Grafana, Uptime Kuma
and dedicated monitoring collectors.

It is not a replacement for a complete SIEM,
an active network scanner or a firewall manager.

## Infrastructure Intelligence

Infrastructure NOC provides a shared intelligence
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

Discovery uses Home Assistant states and entity, device and area registries. Generic metric and device-context heuristics and optional filters help reduce irrelevant information. Registry platform names are used for explicit user filters, not automatic classification; documented optional diagnostic provider identities remain supported. Native views regenerate when the strategy runs; live entity states update through Home Assistant.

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

## Related monitoring projects

Optional integrations can provide additional monitoring entities for your Home Assistant infrastructure:

- [Infrastructure HA Monitor](https://github.com/ChristophKomenda/infrastructure-ha-monitor) — host and service monitoring.
- [Pironman 5 Home Assistant](https://github.com/ChristophKomenda/pironman5-homeassistant-container) — Raspberry Pi hardware diagnostics.
- [Powerline2MQTT](https://github.com/ChristophKomenda/powerline2mqtt) — Powerline network monitoring.
- [Windows2MQTT](https://github.com/ChristophKomenda/windows2mqtt) — Windows monitoring.
- [Bitcoin Node Monitor](https://github.com/ChristophKomenda/bitcoin-node-monitor) — Bitcoin node diagnostics.
- [Linux Firewall Monitor](https://github.com/ChristophKomenda/linux-firewall-monitor) — selected firewall, SSH, Docker and configuration drift observations.

These are optional, not dependencies.

## Real-world validation

### v1.4.0-rc.2 — Global Portability

Validated using the same read-only snapshot from
the maintainer's Home Assistant infrastructure.

| Validation metric | Result |
| --- | ---: |
| Python regression tests | **195/195** |
| Additional tests since RC.1 | **42** |
| Global Portability tests | **25/25** |
| Semantic classification tests | **17/17** |
| Neutral discovery entities | **622** |
| Existing entities retained | **612/612** |
| Existing classifications changed | **0** |
| Repository statistic false positives removed | **4** |
| Dashboard views retained | **9/9** |
| Diagnostic provider groups retained | **4/4** |
| Missing dashboard references | **0** |

The optional legacy configuration reproduced the
RC.1 dashboard configuration exactly.

Published release artifacts and SHA256 checksums
were verified.

These are installation-specific validation results,
not universal performance benchmarks.

Native options-flow runtime, broader Home Assistant
compatibility, browser rendering, multilingual
classification and actual upgrade execution remain
separate validation areas.

[Explore RC.2 release evidence](https://github.com/ChristophKomenda/infrastructure-noc/releases/tag/v1.4.0-rc.2)


<details>
<summary><strong>Earlier releases and historical validation evidence</strong></summary>

### v1.4.0-rc.1 — Security Observability

Validated against the maintainer's existing
Home Assistant Container infrastructure.

| Validation metric | Result |
| --- | ---: |
| Python regression tests | **153/153** |
| Feature CI checks | **12/12** |
| Home Assistant states evaluated | 1,520 |
| Registry entities | 1,797 |
| Registry devices | 135 |
| Discovered infrastructure entities | **612** |
| Physical Linux collectors | **2** |
| Raw firewall metrics resolved | **38/38** |
| Generated dashboard views | **9** |
| Missing entity references | **0** |

A separate administrator-only review dashboard
was successfully generated, saved and verified.

Published release artifacts were verified.

These are installation-specific validation results,
not universal performance benchmarks.

Native runtime, browser rendering, MQTT expiry,
optional summary runtime and actual upgrade execution
remain separate validation gates.

[Detailed validation and limitations](docs/security-validation-v140.md)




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

v1.1.0 passed 33 Python unit tests, JavaScript strategy tests, Hassfest and HACS validation without exclusions. Native dashboard rendering was checked in the maintainer's browser. These are historical validation results for v1.1.0; they do not establish runtime compatibility for later releases.

</details>

## Privacy, safety and limitations

The integration processes data locally and does not perform active network scans or send telemetry. The native WebSocket endpoint is administrator-only and the integration does not write stored Lovelace configuration. Keep the strategy dashboard admin-only.

Discovery is heuristic and requires existing monitoring entities. It does not collect host metrics directly, discover physical network topology or perform automatic root-cause analysis. Incident indicators are not a complete health guarantee. Other unavailable metrics remain visible in detail views. Newly available states without registry changes may require reopening the dashboard.

The standalone sync requires explicit adoption of an exact matching preview. It skips unchanged configurations, refuses external edits, saves a local backup before replacing and verifies the result. HA does not provide atomic compare-and-swap here; avoid concurrent editing. Failed writes or verification may require manual recovery. Stop the timer before restoring or editing. Restore with `.venv/bin/python noc.py --path infrastructure-noc-preview --restore /path/to/backup.json --apply --replace`; inspect the ownership baseline before resuming synchronization.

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

## Frequently asked questions

**Does Infrastructure NOC replace Grafana or Uptime Kuma?** No. It organizes monitoring entities already exposed to Home Assistant and can complement dedicated monitoring tools.

**Can I monitor multiple Raspberry Pis, Windows PCs or Docker hosts?** Yes, if their monitoring integrations expose suitable entities in HA. No specific hardware is required.

**Is Infrastructure NOC available in HACS?** Yes, it is included in the [HACS default catalog](https://github.com/hacs/default/pull/15895). Search for Infrastructure NOC in HACS / Marketplace and follow [Installation](#installation).

**Why is my device missing?** Check that its monitoring entities exist, are enabled and visible, match discovery heuristics and are not excluded by filters. Reopen the dashboard after changes.

**Can I run native and standalone versions together?** Yes, use separate dashboard URLs. Native generation does not modify the standalone dashboard.

## Uninstall

Native: delete the strategy dashboard, remove the JavaScript resource, remove the integration entry, remove the component files through your installation method and restart HA. Standalone: run `bash uninstall.sh --confirm` to remove systemd units and the local credential file. It retains dashboard, source, state and backups. Delete the dashboard through HA Settings if desired and revoke the dedicated token.

## Built with community feedback

Infrastructure NOC improves through real-world
usage, constructive feedback and transparent
technical validation.

Special thanks to **[@fidpa](https://github.com/fidpa)**
for identifying installation-specific discovery
restrictions in
[issue #6](https://github.com/ChristophKomenda/infrastructure-noc/issues/6).

This feedback inspired the Global Portability
initiative, configurable discovery exclusions,
semantic classification improvements and
42 additional regression tests.

[Community issue](https://github.com/ChristophKomenda/infrastructure-noc/issues/6)
· [Implementation PR](https://github.com/ChristophKomenda/infrastructure-noc/pull/15)
· [Release acknowledgement](https://github.com/ChristophKomenda/infrastructure-noc/releases/tag/v1.4.0-rc.2)

## Contributing and support

Feedback, compatibility reports and contributions are welcome. When reporting an issue, include HA version, installation type and sanitized logs; never share tokens, private entity inventories or backups.

Run `python -m unittest discover -s tests -v` and `node tests/test_strategy.cjs` for development checks. CI includes Python tests, shell syntax checks, dependency audit, Hassfest, HACS and strategy validation. A manual workflow produces a ZIP and SHA256 checksum. `bash prepare-repo.sh` stages allowlisted source; review before publishing. See [release checklist](RELEASE_CHECKLIST.md), [changelog](CHANGELOG.md) and [security policy](SECURITY.md).

### Help improve Infrastructure NOC

- [Report an issue](https://github.com/ChristophKomenda/infrastructure-noc/issues)
- [Explore releases](https://github.com/ChristophKomenda/infrastructure-noc/releases)
- [Support development](https://github.com/sponsors/ChristophKomenda)

**If the project saves you time, consider starring
the repository.** It helps other Home Assistant users
discover the project.

## License

[MIT](LICENSE). Community project, not an official Home Assistant Core integration.

---

**See. Understand. Act.**

*Universal by design. Configurable by choice. Local by default.*
