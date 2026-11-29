# 14 — Community & outreach

*[Deutsche Version](../de/14_community.md) (primary, authoritative)*

Where the project was presented, what text was used there and where it is
listed as a directory entry. Simply add new forums/platforms to the table and
as a section of their own below it.

## Overview

| Where | Link | Date | Status |
|---|---|---|---|
| Home Assistant Community Forum (English), category "Share your Projects → Custom Integrations" | <https://community.home-assistant.io/t/askoheat-askoma-pv-heating-element-custom-integration-local-no-cloud/1030960> | 2026-10-29 | published, no replies yet (as of publication) |
| HACS default store / Marketplace catalog | <https://github.com/hacs/default/pull/12952> | 2026-10-29 (merged 2026-11-02) | accepted, ASKOHEAT+ is in the default catalog |

Further planned places (not done yet): German-language Home Assistant forum,
photovoltaic forums (heating element/self-consumption section), a note to
Askoma asking them to link the project.

## Who answers, where?

- **Bugs and wishes:** preferably as an issue on GitHub
  (<https://github.com/Andreas8476/AH-HomeAssistent-AddOn/issues>).
- **Forum and pull request:** check regularly for questions and answer
  there. The pull request at `hacs/default` is done (merged), no further changes needed.
- **For bugs/improvement requests coming from replies:** fix in the repo,
  publish a new release (see [13_updating.md](13_updating.md)).

## Home Assistant Community Forum (English)

- **Title:** `ASKOHEAT+ (Askoma PV heating element) custom integration – local, no cloud`
- **Category:** Share your Projects → Custom Integrations
- **Tags:** energy, custom-template, heater
- **Attached images:** `HA_AH_Ausschnitt_Dashboard.png`,
  `HA_AH_Ausschnitt_Einstellungen.png` (from `product_pics/`)
- **Note on the text:** it states that the integration was developed with
  the help of Claude (AI assistant) — identical to the README.

Published text (as of 2026-10-29, v0.10.1):

```markdown
Hi everyone,

I built a custom integration for the **ASKOHEAT+ PV heating element by Askoma** and wanted to share it. It talks directly to the device over its local interface, so no cloud is needed.

**What it can do**
- Read all values: temperatures (sensors 0–4), heating power, heater step, status and errors
- Control: heater step, load setpoint, feed-in value, emergency mode
- Link the feed-in value or load setpoint to your meter or inverter sensor without any automation. You can pick the source right in the dashboard.
- Configure all temperature functions of the device's web UI from Home Assistant: heat pump request, minimum temperature, low tariff, feed-in value, load setpoint, heater step, legionella protection (switches, temperatures, time windows, sensor selection)
- Ready-made dashboard with images of the heating element and history graphs, generated automatically per device
- Several devices at once

**Installation:** via HACS as a custom repository (step-by-step guide in the repo, also for beginners). HACS shows updates as usual. I have also submitted it for the HACS default store.

**Tested** with two devices (a flange heater with 19 stages and a 5.2 kW variant). I would be especially happy about feedback from other models.

Repo, docs and screenshots: https://github.com/Andreas8476/AH-HomeAssistent-AddOn

The documentation is available in German and English. The integration was developed with the help of Claude (an AI assistant).

Questions, bugs and wishes are welcome here or as an issue on GitHub.
```

### Revised post (as of 2026-11-29, v0.15.2)

This text replaces the first post (pencil icon under the post) so new readers
see the correct state. Edits don't send a notification, hence the short reply
in the follow-up below. When editing, replace the images with the new ones:
`HA_AH_Ausschnitt_Dashboard.png`, `HA_AH_Dashboard_Smartphone.png` and
`HA_AH_Ausschnitt_Einstellungen.png` (from `docs/product_pics/`).

About the tested devices: only the flange heater with 19 stages is fully
tested (reading and controlling). The second device (5.2 kW variant) is the
productive heating element, controlled by Solar Manager and set to Monitoring
mode; nothing is deliberately written there.

```markdown
Hi everyone,

I built a custom integration for the **ASKOHEAT+ PV heating element by Askoma** and wanted to share it. It talks directly to the device over its local interface, so no cloud is needed.

**What it can do**
- Read all values: temperatures (sensors 0–4), heating power, heater step, status and errors
- Control: heater step, load setpoint, feed-in value, emergency mode. Values are sent as HTTP PUT with JSON, so the device shows "HTTP PUT JSON connected"; older firmware falls back automatically.
- **Operating mode** with three levels: *Monitoring* (Home Assistant only reads), *Manual* (only values you set yourself) and *Energy manager* (Home Assistant controls everything and keeps sending). Switchable right in the dashboard. If your heating element is controlled by something else (e.g. Solar Manager or a Modbus master), use Monitoring.
- Link the feed-in value or load setpoint to your meter or inverter sensor without any automation. You can pick the source right in the dashboard.
- Configure all temperature functions of the device's web UI from Home Assistant: heat pump request, minimum temperature, low tariff, feed-in value, load setpoint, heater step, legionella protection (switches, temperatures, time windows, sensor selection)
- Ready-made dashboard, generated automatically per device: status tiles, all send commands in one card, history graphs, images of the heating element, and a layout that works on a phone
- Several devices at once

**Installation:** ASKOHEAT+ is in the default catalog. On Home Assistant 2026.11 or newer open Settings → Marketplace, search for "ASKOHEAT+" and install it. On 2026.10 or older, search for it in HACS. No custom repository and no GitHub login needed. Updates show up under Settings → Updates.

**Tested** with a flange heater with 19 stages (reading and controlling). A second device, a 5.2 kW variant, runs here read-only in Monitoring mode because it is controlled by Solar Manager. I would be especially happy about feedback from other models.

**Please note:** this is a private project and not official software of ASKOMA AG. Askoma is not involved in it and does not provide any support for it. Please don't contact Askoma about this integration; use this thread or an issue on GitHub instead.

Repo, docs and screenshots: https://github.com/Andreas8476/AH-HomeAssistent-AddOn

The documentation is available in German and English. The integration was developed with the help of Claude (an AI assistant).

Questions, bugs and wishes are welcome here or as an issue on GitHub.
```

### Follow-up for the published forum post (suggested)

The published text above (2026-10-29) still says "custom repository". Since
2026-11-02 ASKOHEAT+ is in the default catalog; a short reply under the post
keeps it correct:

> **Update:** ASKOHEAT+ is now in the default catalog. On Home Assistant 2026.11
> and newer just open Settings → Marketplace, search for "ASKOHEAT+" and
> install it; on 2026.10 or older, search for it in HACS. No custom repository
> and no GitHub login needed. Current version: v0.15.2 (HTTP PUT JSON writes,
> operating modes monitoring / manual / energy manager, mobile-friendly
> dashboard).

## German text (for German forums, not published yet)

**Title:** `ASKOHEAT+ (Askoma PV-Heizstab) in Home Assistant – lokal, ohne Cloud`

The German text is in [the German version of this document](../de/14_community.md#deutschsprachiger-text-für-deutsche-foren-noch-nicht-veröffentlicht).

## HACS default store (today: Marketplace catalog)

- **Pull request:** <https://github.com/hacs/default/pull/12952> (entry
  `Andreas8476/AH-HomeAssistent-AddOn` in the file `integration`).
- **Submitted:** 2026-10-29, with release v0.10.1 (created after the first
  green runs of the HACS action and hassfest, as the template requires).
- **Accepted:** 2026-11-02, merged after review by frenck. ASKOHEAT+ has been
  in the default catalog ever since. Users find it directly via the search in
  the Marketplace (Home Assistant 2026.11 and newer) or in HACS (up to
  2026.10), without adding a custom repository.
  [04_installation.md](04_installation.md) has been adapted accordingly.
- **Reviewer remark (non-blocking):** `docs/` and `product_pics/` did not
  belong in the integration folder because they are copied on every
  installation (about 2 MB). Done in v0.15.1, both now live in `docs/` in the
  repo root.
- **Further versions:** need no new request. Publishing a new GitHub release is
  enough ([13_updating.md](13_updating.md)).
- **Note:** since Home Assistant 2026.11 HACS is built in as the
  **Marketplace** (developer guide:
  <https://contributors.home-assistant.io/marketplace/>). The catalog remains
  `hacs/default`.

## Adding a new place (template)

```markdown
## <Name of the platform>

- **Link:** <URL>
- **Date:** <YYYY-MM-DD>
- **Category/tags:** …
- **Notes:** (rules of the platform, attached images, …)
- **Text:** (paste the published text here)
```
