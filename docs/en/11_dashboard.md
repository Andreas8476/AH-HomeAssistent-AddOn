# 11 — Dashboard (phase 3)

*[Deutsche Version](../de/11_dashboard.md) (primary, authoritative)*

## What it is

A dedicated Lovelace dashboard "ASKOHEAT+", provided by the integration
itself (since v0.16.0, see below) — **its own view
(tab) per configured ASKOHEAT+ device**, with two `picture-elements` cards
per view, showing Andreas' own Askoma render images as a background and
positioning live values as overlay labels directly on the image:

- **Card 1** (`custom_components/askoheat_plus/images/boiler-sensors.png`): temperature sensors
  0–4 (sensor 0 = always at the heating element) plus the current heater
  load, plus a line with the time of the last update (a "heartbeat") and
  the device's IP address.
- **Card 2** (`custom_components/askoheat_plus/images/boiler-meter.png`): target heater step at
  the tank, load setpoint and feed-in value at the meter cabinet in the
  image.
- Two **history graphs** (`history-graph`): temperature history (sensors
  0–4) and heater load history, both defaulting to `hours_to_show: 24`.
- An additional **fallback table card** with the same values as a plain
  list (in case the image overlays fail to load, or you just prefer a
  table).

**Layout (since v0.15.0, sections view):** every device view is a
`type: sections` view with at most three columns. On a smartphone the sections
stack automatically, on the desktop they sit side by side:

| Section | Content |
|---|---|
| 1 Status & control | Header (last updated, IP), **tiles** (temperature, heating power, heater step, control connection, device status), then "Control": **operating mode** with explanation, **Send to the ASKOHEAT+** (target heater step, load setpoint, feed-in value, sources, emergency mode) and **All values (details)** |
| 2 History & functions | Temperature history, heating power history, temperature functions |
| 3 Pictures | Heating element and meter cabinet picture with labels |

> [!NOTE]
> **Smartphone:** the labelled pictures (section 3) are barely readable on
> narrow screens (labels overlap, text too small). Below 600 px width they are
> hidden via a `visibility` condition; the tiles at the top show the same
> values. In `dashboard_views.py` this can be changed with
> `MOBILE_SHOW_IMAGES = True` (pictures then at the very bottom).

**Preview screenshots:** `dashboard/preview.py` starts a headless Chromium,
logs in with a long-lived access token and saves per view screenshots for
desktop (1440 px), tablet (820 px) and smartphone (390 px). The user creates
the token (profile → security) and passes it via `HA_TOKEN` or `--token-file`;
it is not stored in the repo. Prerequisites on the Alpine host: `apk add
chromium nodejs font-noto-emoji`, `pip install playwright` and
`PLAYWRIGHT_NODEJS_PATH=$(which node)`.

**Label positions (image 1):** the tank contains two visually distinct
parts: the large heating coil (heat-exchanger spiral) and the actual
ASKOHEAT+ heating element (the smaller orange coil beneath/behind it,
right next to the white sensor puck). Current layout (per Andreas'
sketch): T0 sits directly right of the ASKOHEAT+ heating element; T1–T4
are cleanly right-aligned with T0 (the same `left` column); the heater
load is centered below the heating element. In image 2, "Stufe" was moved
off the tank onto the open wall/floor area, so the heating element stays
visible there too.

**Heartbeat/timestamp:** the markdown card above image 1 shows
`Zuletzt aktualisiert: vor …` ("last updated: … ago") as a Jinja template,
read from the `last_update` diagnostic entity's timestamp (tracked by the
coordinator on every successful poll — so it reflects the last successful
poll cycle, not just "the integration is running"). Right below it: the
device's IP (`📡 Gerät: ...`), read from the `host` field of that device's
config entry (`.storage/core.config_entries`), not from an entity.

**History graphs:** Andreas wanted a quick look at the temperature/load
history without switching to the entity history view separately.
`history-graph` is the fitting built-in Lovelace card for that — needs no
extra recorder configuration, since Home Assistant records sensor history
by default anyway. `hours_to_show: 24` is the default range Andreas asked
for (changeable via `HISTORY_TEMPERATURE_KEYS`/`HISTORY_LOAD_KEY` or the
`hours_to_show` value in `dashboard_views.py`).

> [!NOTE]
> **About the images:** these are Andreas' own, unmodified
> original Askoma render images — I have no way to generate new images. The
> positioning of the overlay labels (percentage coordinates) is a sensible
> starting point, not a precision measurement of real sensor positions. For
> multiple devices, the **same** image pair is currently used for every view
> (no photo per device model available) — but content-wise each view is
> correctly separated, since each view points at that device's own entities.

## Temperature functions and source selection

The left column of each device view contains, below "Alle Werte", a second
card **"Temperatur-Funktionen"**, modelled on the tile of the same name in
the device web UI: one section per function with an "enabled" switch,
temperature and, where applicable, from/to time window, plus sensor,
legionella protection (interval, start time, heat-up limit) and the button
"reload settings from the device". All directly operable. Entity details:
[05_entities.md](05_entities.md). Shared due to the device: temperature for
feed-in value/load setpoint (one value) and the sensor (one value for all
functions except legionella protection) — hence it appears in both rows or
only once.

"Alle Werte" also has a **"↳ … source"** select under load setpoint and
feed-in value to link an entity directly, see
[10_automation.md](10_automation.md).

## Multiple heating elements: automatic, no script (since v0.16.0)

How the dashboard is built:

```mermaid
flowchart LR
    CE["Configured ASKOHEAT+ devices<br/>(config entries)"] --> DV
    ER["Entity registry<br/>current entity IDs"] --> DV
    DV["dashboard_views.py<br/>one view per device"] --> DASH["ASKOHEAT+ dashboard<br/>in the sidebar"]
```

The integration provides the dashboard **itself**
([`dashboard.py`](../../custom_components/askoheat_plus/dashboard.py)):

- When the first device is set up, it registers the "ASKOHEAT+" dashboard
  (URL `/askoheat-plus`, icon `mdi:radiator`) in the sidebar. After the last
  device is deleted, it disappears again.
- The Lovelace config is built **on every request** from the entity registry
  ([`dashboard_views.py`](../../custom_components/askoheat_plus/dashboard_views.py)).
  Adding or renaming a device, changing its area: the views adapt without a
  script or restart; open browsers get a reload hint.
- Disabled entities (e.g. an unconnected sensor T4) are left out instead of
  showing as "unavailable".

**Why:** Up to v0.15.x, `dashboard/generate_dashboard.py` generated a YAML file
that had to be registered in `configuration.yaml`, and the images had to be
copied to `www/` by hand. The Marketplace only installs
`custom_components/askoheat_plus/`, so on a fresh install the dashboard was
missing entirely (noticed on the first install at a friend's, 2026-12-04).

**Technical note:** The dashboard is a subclass of `LovelaceConfig` (an
internal class of the Lovelace integration), added to
`hass.data[LOVELACE_DATA].dashboards` and registered as a Lovelace panel.
This is not an official API. If it breaks after a Home Assistant update, the
integration only logs a warning and otherwise keeps working.

## Editing and customizing

The dashboard runs in "YAML" mode and is **not editable** in the UI (it is
regenerated constantly). To customize: create a new dashboard of your own →
⋮ → Edit → ⋮ → Raw configuration editor → copy the cards from here. Your own
dashboard is never touched by updates, but also won't adapt to new devices
automatically.

Permanent changes to the default layout (label positions `SENSOR_ELEMENTS`/
`METER_ELEMENTS`, `hours_to_show`, `MOBILE_SHOW_IMAGES`, etc.) belong in
`dashboard_views.py`.

## Images

The images live in the integration folder under
`custom_components/askoheat_plus/images/` and are served by the integration at
`/askoheat_plus_static/boiler-sensors.png` and `…/boiler-meter.png`. They ship
with every Marketplace install and update. (Previously: a copy under
`www/askoheat_plus/`, because the `/local/` server doesn't follow symlinks out
of `www/` — no longer needed.)

## Migrating from v0.15.x

If you registered the dashboard yourself earlier, **remove** the old block
from `configuration.yaml` and restart Home Assistant:

```yaml
lovelace:
  dashboards:
    askoheat-plus:      # <- delete this entry
      mode: yaml
      filename: askoheat_plus/dashboard/askoheat_plus_dashboard.yaml
```

As long as it exists, the integration does not create its dashboard (same
URL) and logs a warning. The old copy under `www/askoheat_plus/` can be
deleted.

## Preview screenshots

`dashboard/preview.py` (see above) now reads the views directly from Home
Assistant (`lovelace/config`) instead of the former YAML file.
