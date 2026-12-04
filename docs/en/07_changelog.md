# 07 — Changelog

*[Deutsche Version](../de/07_changelog.md) (primary, authoritative)*

Change log for this project. Separate from the overall HA setup's global
`/homeassistant/docs/changelog.md` (which only briefly points to this
project).

## 2026-09-25 — Phase 1: reading (initial build)

- Project created: `custom_components/askoheat_plus/` as a self-contained,
  HACS-capable repo under `/homeassistant/askoheat_plus/`, mounted into
  `custom_components/` via a symlink.
- Architecture: `DataUpdateCoordinator` polls only `gethome.json` (one
  request per cycle, default 30s), four further endpoints
  (`getwizard_status.json`, `gettemperature_calibration.json`, `getreg.json`,
  `getwizard.json` reserved for later) are loaded once at startup.
  Endpoint selection and the "don't overload the ESP32" requirement came
  from Andreas.
- Config flow with a connection test, `unique_id` = the device's `DEVICEID`.
- 13 sensors + 5 binary sensors, all read-only. Details:
  [05_entities.md](05_entities.md).
- Deliberate omissions: free-text relay counters, personal-data fields from
  `getreg.json` (`USER_CONTACT`/`INSTALLER_CONTACT`).

## 2026-09-25 — Verification + Modbus flag reference

- Phase 1 verified against the real test device (`192.168.20.54`, model
  "AHF280-TI-plus-15.8"): all sensors/binary sensors deliver plausible
  values, including the once-loaded `gettemperature_calibration.json`
  sensors. Device configuration was correctly detected dynamically
  (a different model than in the original sample dump).
- New reference doc [09_modbus-status-flags.md](09_modbus-status-flags.md):
  bit-by-bit meaning of the status/error registers (`MODBUS_VAL_STATUS`,
  `MODBUS_VAL_STATUS_EXTENDED`, `MODBUS_VAL_ERROR_STATUS`, among others),
  from the manufacturer's official Modbus register documentation. Currently
  only serves as a cross-check/basis for later extensions, no new entities.
- Repo pushed to GitLab: `git@gitlab.com:SyberAlf/ah-homeassistent-addon.git`,
  tag `v0.1.0`. An additional root `CHANGELOG.md` (Keep a Changelog/SemVer)
  complements this document for a clean release history on GitLab.

## 2026-09-25 — Phase 2: control

- Three `number` entities (`number.py`): target heater step, load setpoint,
  feed-in value. Written via the documented inline-command endpoints
  (`heater%20step`, `load%20setpoint`, `load%20feedin`), ranges dynamic from
  `ASKOHEAT_PLUS_INFO.NUMBER_OF_STEPS`/`MAX_POWER` or static (int16 range)
  for the feed-in value.
- `api.py`: new method `async_send_command`, uses the same client as
  reading, no extra coordinator/polling.
- **Cleanup:** removed the phase-1 diagnostic sensors `set_heater_step` and
  `set_load_feedin` (redundant with the new number entities, which display
  the same value and can also set it). The corresponding entity registry
  entries aren't automatically deleted by Home Assistant, but show
  `unavailable` — removable manually in the settings.
- Deliberately **did not** implement an automatic keep-alive against the
  60s revert of set values (per the manufacturer docs) — would have
  contradicted the "protect the ESP32" principle from phase 1. Anyone
  wanting continuous control has to periodically re-set the value
  themselves (e.g. via an HA automation).

## 2026-09-25 — Keep-alive, GitHub mirror, attribution, automation blueprint

- **Correction to the keep-alive decision above:** after a live test,
  Andreas clarified that resending regularly is unproblematic for the ESP32
  and is in fact expected by the manufacturer ("continuously controlling
  device"). Every number entity now implements a built-in keep-alive: every
  `NUMBER_KEEPALIVE_INTERVAL` (45s) the last-set value is resent, as long as
  it is `≠ 0`; stops at `0` or when the entity is removed. `native_value`
  prefers the internally held value (instant UI feedback). Details:
  [02_api-reference.md](02_api-reference.md).
- New automation blueprint [`blueprints/askoheat_plus_feedin_from_meter.yaml`](../../blueprints/askoheat_plus_feedin_from_meter.yaml)
  links any meter/inverter power sensor to the feed-in value
  (`number.load_feedin`) — import instructions in the new
  [10_automation.md](10_automation.md). Deliberately a blueprint instead of
  a hardwired config option (more flexible, no extra setup step).
- **GitHub mirror set up:** `github.com/Andreas8476/AH-HomeAssistent-AddOn`,
  since HACS only supports public GitHub repos (GitLab stays the main repo).
  **From now on, mandatory: every commit goes to both remotes** (`origin` +
  `github`), see [06_development.md](06_development.md). `manifest.json`
  `documentation`/`issue_tracker`/`codeowners` now point at the real GitHub
  repo.
- Full HACS installation guide including initial HACS setup in
  [04_installation.md](04_installation.md).
- Attribution added (README, `01_overview.md`, `LICENSE`): Andreas
  Stegemann + Claude (Sonnet 5), noting Andreas' employment at ASKOMA AG
  (a private project, not official ASKOMA software).

## 2026-09-25 — Emergency mode switch

- New `switch` entity `emergency_mode` (`switch.py`): controls emergency
  mode via the parameter-less `on`/`off` endpoints (the physical button on
  the device, no 60s revert, so no keep-alive needed). Replaces the
  same-named read-only binary sensor from phase 1.
- `api.py`: new method `async_send_bare_command` for parameter-less
  commands.
- Confirmed live: the new switch correctly captured a real state change on
  the test device (`off → on → off` during a restart).
- Cleanup: removed orphaned entity registry entries
  (`sensor..._soll_heizstufe`, `sensor..._soll_einspeisewert` from phase 2,
  plus the superseded `binary_sensor..._notbetrieb`) directly in
  `.storage/core.entity_registry` (backup taken first), since no long-lived
  access token was available for UI-side deletion.
- Clarified: setting the number entities manually (target heater step,
  load setpoint, feed-in value) already works without further action,
  independent of any additional automation link.

## 2026-09-25 — Phase 3: dashboard

- `sensor.py`: added `temperature_sensor_1`..`4` (previously only sensor
  0) — a prerequisite for the 4 temperature displays wanted on the
  dashboard. Disabled by default if not connected on the device.
- New, dedicated YAML-mode Lovelace dashboard "ASKOHEAT+"
  (`dashboard/askoheat_plus_dashboard.yaml`), registered via a new
  `lovelace:` block in `configuration.yaml` (previously this setup only had
  UI-managed dashboards). Two `picture-elements` cards using Andreas' own
  Askoma render images (`dashboard/images/`) as a background with live
  values as overlay labels (temperature sensors 0–4 + heater load at the
  tank; target heater step, load setpoint, feed-in value at the meter
  cabinet). Details including customization notes for other users:
  [11_dashboard.md](11_dashboard.md).
- **Important technical finding:** the existing symlink trick
  (`custom_components/`) does **not** work for dashboard images — Home
  Assistant's `/local/` server doesn't follow symlinks pointing outside
  `www/` (404). The images therefore additionally live as a real copy in
  `www/askoheat_plus/`, to be kept in sync with `dashboard/images/`.
- YAML gotcha: Home Assistant's own YAML loader (`annotatedyaml`) treats
  `<<: *anchor` plus extra keys in the same mapping as a duplicate-key
  warning instead of merging cleanly (unlike plain PyYAML) — the dashboard
  YAML was therefore deliberately written without anchors/merge keys.
- Verified live: both images under `/local/askoheat_plus/*.png` return
  HTTP 200, `ha core check`/restart clean, no more duplicate-key warnings
  in the log.

## 2026-09-25 — Dashboard fine-tuning, installation-doc additions

- After screenshot feedback from Andreas: widened label spacing on the
  dashboard (setpoint/feed-in value were almost on top of each other with
  only ~12 percentage points of spacing), spread the temperature-sensor
  labels more widely across the coil instead of stacking them tightly.
- "All values" fallback card: explicit short `name:` overrides for every
  entity, since the full default names (including the device name) were
  truncated in the entities card.
- `docs/de/04_installation.md`: the terminal/SSH add-on as a prerequisite
  for the initial HACS install is now explicitly named under
  "Prerequisites" (previously only implicit in step 1), including the
  terminal-less alternative (file editor/Samba).
- **Followed up at Andreas' request:** merely mentioning the terminal
  add-on wasn't enough — the goal is a guide a technically inexperienced
  user can follow from scratch. Step 1 of the HACS option is now a
  complete click-by-click guide to installing a terminal add-on (open the
  add-on store, search/install/start "Terminal & SSH"), step 2 similarly
  expanded for HACS itself (including creating a GitHub account, the
  device-code flow explained). Steps renumbered (1–5).

## 2026-09-25 — ASKOMA logo, reconfigure after setup

- **ASKOMA logo added** (`custom_components/askoheat_plus/brand/`):
  `icon.png`/`icon@2x.png` (a square crop of the mountain+cross glyph from
  Andreas' original logo; HA 2026.3+ reads custom-integration icons
  directly from the component folder, no central-repo entry needed —
  same pattern as `froeling_lambdatronic_modbus/brand/icon.png`),
  `logo.png` (light-mode wordmark), `dark_logo.png`/`dark_logo@2x.png`
  (dark-mode variant). Image cropping done locally with Pillow in an
  isolated venv (system Python deliberately left untouched).
- **New: reconfigure after setup.** `config_flow.py` now implements
  `async_step_reconfigure` — host/port/polling interval can be changed any
  time via "Devices & Services → ASKOHEAT+ → ⋮ → Reconfigure", not just at
  initial setup. Same connection test as initial setup, plus protection
  against accidentally repointing an entry at a different physical device
  (`_abort_if_unique_id_mismatch`). API methods verified by looking
  directly at the actually installed `homeassistant` source via
  `docker exec homeassistant` (container access newly discovered this
  session) — more reliable than the previous plain `py_compile` check.

## 2026-09-25 — Multi-device test: dashboard generator, more robust error handling

- Andreas set up a second device ("SONNENBOOSTER 5,2 kW") as a test. This
  revealed: temperature sensors 1–4 appeared to be missing — actually just
  disabled by default as designed (not a bug), confirmed directly in the
  second device's entity registry.
- **Clarified (no code needed):** Home Assistant already auto-removes the
  device and all its entities from the registry when a config entry is
  deleted (`async_clear_config_entry`, core behavior, verified in the
  actual HA source via `docker exec`). Recorder history data is
  deliberately kept (HA design), no special handling needed on our side.
- **New: `dashboard/generate_dashboard.py`.** Generates
  `askoheat_plus_dashboard.yaml` automatically from the current
  device/entity registry — one view per configured ASKOHEAT+ device, any
  number of them. Solves the problem that plain Lovelace YAML has no
  generic "one card per device" logic, and entity IDs differ per device
  (some with, some without an area prefix). Details:
  [11_dashboard.md](11_dashboard.md).
- `api.py`: broadened exception handling to include `RuntimeError`
  (previously only caught `aiohttp.ClientError`/`TimeoutError`) — noticed
  on the second test device that aiohttp's "Session is closed" during a
  restart, mid-request, ended up as an unhandled error in the log
  (cosmetic, not a functional bug, only occurred during shutdown).
- The second test device is missing `gettemperature_calibration.json` and
  `getreg.json` (HTTP 404, presumably a different firmware version) —
  already correctly handled as a warning rather than an error by the
  existing per-secondary-endpoint try/except, no change needed.

## 2026-09-25 — Auto-enabling temperature sensors 1–4, dashboard label position fixed

- **Temperature sensors 1–4 now enable automatically instead of requiring
  manual activation:** Andreas' feedback (a screenshot showed warning icons
  for the disabled sensors) — an entity should be enabled as soon as the
  device reports a real value, instead of having to enable it manually in
  the entity settings. `sensor.py` now determines live at every setup, per
  device, whether `TEMP_SENSOR_1`..`_4` are connected (neither the text
  `"not connected"` nor the numeric sentinel `9999`) and sets
  `entity_registry_enabled_default` accordingly — and also automatically
  re-enables already-existing, previously disabled entities as soon as
  they report a value live (no removing/re-adding needed). Checked
  directly against both test devices: device 1 (AHF280) has real values
  for sensors 1–4 → now enabled automatically; device 2 (SONNENBOOSTER)
  only has sensors 1–3 connected (sensor 4 reports `"not connected"`) →
  only 1–3 become enabled, 4 stays disabled.
- **Dashboard, image 1 (heating-element close-up):** Andreas' feedback
  after a screenshot — the value labels (especially T1–T3) sat directly on
  the heating coil and covered it. All six labels (T0–T4, heater load) now
  sit in a shared column right of the coil (`left: 63%`), whose position
  was verified pixel by pixel against `dashboard/images/boiler-sensors.png`
  (the coil never extends past `left: 58%` in this crop). This keeps the
  coil fully visible. Re-run `dashboard/generate_dashboard.py` + `ha core
  restart` to apply the change to both device views.

## 2026-09-26 — Dashboard: ASKOHEAT+ heating element revealed, heartbeat display

- Andreas' feedback after a live test: the actual ASKOHEAT+ heating element
  (the small orange coil next to the sensor puck, distinct from the larger
  heat-exchanger coil) was still covered in image 1 by the T0/heater-load
  labels, and in image 2 by the "Stufe" label. Both moved so the element
  stays fully visible: T0/heater load all the way to the left, T1–T4
  further right (image 1); "Stufe" onto the open wall area next to the tank
  (image 2). Positions re-verified pixel by pixel against both images.
- New: a heartbeat/timestamp line ("Zuletzt aktualisiert: vor …") above
  image 1, via a Jinja template reading `last_updated` of the heater-load
  entity.
- Removed the previous description line ("Sensor 0 sitzt direkt am
  Heizstab...") above image 1 at Andreas' request, deemed no longer
  necessary.

## 2026-09-26 — Dashboard fine layout per sketch: T0 next to the element, T1-T4 right-aligned, watt centered

- Andreas sent a sketch annotated with arrows: T0 should sit right next to
  the ASKOHEAT+ heating element, T1–T4 should be cleanly right-aligned with
  T0, and the heater load centered below it. Implemented and re-verified
  pixel by pixel against `boiler-sensors.png`: T0/T1–T4 are now all at
  `left: 76%` (T0 at `top: 65%`, directly right of the element, whose
  shadow zone there extends to about ~74%), heater load at
  `left: 54%, top: 88%` (centered below the element, below any shadow zone,
  consistently open area).

## 2026-09-26 — Detect device family (ASKOHEAT 2.0 / Classic, with/without EEPROM)

- New diagnostic sensor `device_family`: derives which device family it is
  from the `HARDWARE_VERSION` prefix (per Andreas/ASKOMA AG) — `RCe` →
  "ASKOHEAT 2.0 (mit EEPROM)", `HWe` → "ASKOHEAT Classic (mit EEPROM)",
  `HW` → "ASKOHEAT Classic (ohne EEPROM)". Verified against both test
  devices: device 1 reports `RCe1.0` → "ASKOHEAT 2.0 (mit EEPROM)", device
  2 reports `HW 1.3` (with a space!) → "ASKOHEAT Classic (ohne EEPROM)" —
  the prefix regex works regardless of the space. Disabled by default, like
  the other master-data sensors.

## 2026-09-26 — Built-in link for feed-in value & load setpoint

- Andreas' request: instead of only via the blueprint, the feed-in value
  (and the load setpoint) should also be linkable directly in the
  integration to any other entity, by selection rather than an automation.
- New options flow (`config_flow.py`, `AskoheatOptionsFlow`, reachable via
  "⋮ → Configure"): two optional entity pickers
  (`feedin_source_entity_id`, `setpoint_source_entity_id`), domains
  `sensor`/`number`/`input_number`. Leave empty = no link.
- New module `link.py`: when a link is set, registers a state listener
  (`async_track_state_change_event`) on the source entity and, on every
  change, calls the same `number.set_value` service that manual UI control
  also uses — the existing keep-alive in `number.py` thus applies
  automatically, with no separate resend/write logic in `link.py`. Also
  does a one-time sync right at setup, instead of waiting for the source's
  next state change.
- `__init__.py`: `entry.add_update_listener` automatically reloads the
  integration as soon as the link changes in the options flow — no manual
  restart needed.
- The existing blueprint (`docs/de/10_automatisierung.md`) stays available
  for anyone who needs custom conditions/filters — now presented as the
  "alternative", with the built-in link as the recommended default path.
- **Architecture/model:** pattern adopted 1:1 from
  `froeling_lambdatronic_modbus`, already running in the same Home
  Assistant setup (`FroelingOptionsFlowHandler`), instead of reinventing it
  — including `add_suggested_values_to_schema` for clearable fields
  instead of fixed `default=` values.
- **Verification:** `py_compile` + a real import test (`docker exec`) of
  every affected file, `ha core check` + restart with no errors. A direct
  live test via a manual `.storage/core.config_entries` edit was attempted
  but abandoned: Home Assistant apparently persists config-entry options
  with a similar delayed/debounced save as the entity registry (see the
  known point above) — the manual file edit got overwritten by the next
  internal save. The real end-to-end test via the options-flow dialog in
  the UI is therefore still pending (by Andreas).

## 2026-09-26 — Installer settings as diagnostic sensors (legionella protection, low tariff, heat pump, timeouts)

- At Andreas' request (picked from the `extended.html` proposal below), 13
  new read-only diagnostic sensors from `getwizard.json`: legionella
  protection target temperature + start time, low-tariff window + target
  temperature, feed-in window, heat pump request on/off step + target
  temperature, auto-heater-off timeout, auto-reboot time, communication
  timeout (heater-off/reset). `getwizard.json` newly wired in as a fourth
  secondary endpoint for this (`coordinator.py`,
  `AskoheatSecondaryData.wizard`) — like the other three, loaded only once
  at startup, no extra polling load. All disabled by default like the
  other master-data sensors. Values verified against the real device dump
  (`docker exec` with the actual `getwizard.json` content) — all 13 values
  match exactly.
- **Deliberately read-only for now, no write access:** while investigating
  `extended.html`/`Jxfunc.js`, found that writes happen via
  `POST http://<host>/server1/` with a JSON body (not the device root, as
  first assumed — found in `Jbootloader.js`, `xBASEURL`). The server log
  hints at a pure delta/merge ("Sende nur Batch-Änderungen" — "sending
  only batch changes"), but that's **not yet safely verified** — a planned
  no-op test write against the real test device was correctly blocked by
  the sandbox's safety system (a real write to physical hardware without
  Andreas' direct sign-off). Writable `number`/`time` entities for these
  settings are the next step once the merge-vs-replace question is safely
  resolved (best approach: Andreas changes an uncritical value himself via
  `extended.html` as a test, and we diff `getwizard.json` before/after).

## 2026-09-26 — Write access to installer settings + dashboard graphs/IP

- **Write-access question resolved:** Andreas explicitly authorized live
  testing against his test device (`.54`) — "nothing can go wrong there".
  Live verification of `POST /server1/`:
  - No-op write (`AUTO_REBOOT_HOUR` sent back unchanged) + a full
    before/after diff of every field → only the naturally ticking
    `SOFTWARE_UPDATE` countdown text changed. Confirmed: **pure merge**, the
    rest of the configuration is not replaced.
  - Changed a value (`AUTO_REBOOT_HOUR` 2→3), waited 65s, re-read it: still
    3. Confirmed: **no 60s revert** like the inline commands (heater
    step/load setpoint/load feedin) — no keep-alive needed. Reset to the
    original value afterward.
  - Details/example request: [02_api-reference.md](02_api-reference.md),
    "Writing installer settings" section.
- The 12 previously read-only diagnostic sensors from the last entry
  (except communication timeout, see below) are now **writable entities**:
  6 new `number` entities (`number.py`, `AskoheatWizardNumber`) and 6 new
  `time` entities (new file `time.py`, `AskoheatWizardTime`) for legionella
  protection target temperature/start time, low-tariff window + target
  temperature, feed-in window, heat pump request on/off step + target
  temperature, auto-heater-off timeout, auto-reboot time. `api.py` got
  `async_write_wizard()` for this. After every write,
  `coordinator.secondary.wizard` is updated immediately with the device's
  full response (no waiting for the next poll).
- **Communication timeout deliberately stays read-only** — Andreas'
  explicit request, since a wrong value here could break device
  communication.
- New `Platform.TIME` registered in `__init__.py`.
- Verified live against both of Andreas' configured devices (checked the
  entity registry entry after restart, no errors in `ha core logs`).
- Dashboard: two new `history-graph` cards per device view (temperature
  history sensors 0–4, heater-load history), default `hours_to_show: 24` —
  Andreas' request from the last round, now implemented (see
  [11_dashboard.md](11_dashboard.md)).
- Dashboard: device IP address as an extra line in the markdown card above
  image 1 (`generate_dashboard.py`, from the `host` field of that device's
  config entry, not from an entity).

## 2026-09-26 — Dashboard: 3-column layout

- Per Andreas' sketch (arrows on a screenshot): switched the dashboard from
  the default masonry arrangement to an explicit 3-column layout. Fallback
  table on the far left, meter-cabinet image + heating-element image
  stacked in the middle, the two history graphs on the right. Implemented
  via `type: horizontal-stack` with two nested `type: vertical-stack`
  (middle/right column) in `generate_dashboard.py` — see
  [11_dashboard.md](11_dashboard.md) for details on why these card types
  instead of the default masonry view.
- **Follow-up fix (feedback after a live screenshot):** the columns
  rendered tiny — caused by the default masonry view capping the one
  top-level card (the `horizontal-stack`) at a single masonry column width
  (~500px), forcing the three inner columns to squeeze into that. Fixed
  with `type: panel` on the device view (gives the one card the full
  width). Also swapped the middle column's order per request: the
  heating-element image ("Temperaturen & Leistung") now on top, the
  meter-cabinet image below it.

## 2026-09-26 — Images in product_pics/, usage guide, README links checked

- This time Andreas provided the 4 HA screenshots + 5 product images via a
  real file copy into the container filesystem (`/home/andreas/`, not
  pasted/inline) — all 9 copied to
  `custom_components/askoheat_plus/product_pics/`.
- New doc [12_usage.md](12_usage.md) (DE:
  [12_bedienung.md](../de/12_bedienung.md)): a short guided tour with the 4
  HA screenshots through the dashboard, the auto-generated device page, the
  reconfigure dialog, and the links options flow. Linked from the README.
- `RC_Einschrauber.png` (screw-in heating element product photo) embedded
  at the top of the README for recognition.
- **README links checked:** verified every doc link in the README live
  against the GitHub page (target file exists, page renders content
  instead of a 404) — found nothing broken. Could not automatically
  cross-check GitLab (its file browser is a JavaScript app, my fetch tool
  only ever sees the loading placeholder regardless of the actual link
  target) — if a specific link there still doesn't work, I need the exact
  link/page from Andreas to fix it.

## 2026-10-29 — Temperature functions + "Reload settings" button

- At Andreas' request (screenshot of the "Temperatur Funktionen" tile of the
  device web UI): all temperature programs are now readable and writable.
  Bit layout reconstructed from `Jextended.js` of the device web UI:
  - "Enabled" checkboxes = bits in `MODBUS_CON_INPUT_SETTING`
    (`0x0080` heat pump request/emergency, `0x0200` minimum temperature,
    `0x0100` low tariff, `0x0004` feed-in value, `0x0008` load setpoint,
    `0x0010` heater step), legionella protection = `0x8000` in
    `MODBUS_CON_LEGIO_SETTING`.
  - Sensor = bits `0x0001`–`0x0010` in `MODBUS_CON_TEMPERATURE_SETTING`
    (or `MODBUS_CON_LEGIO_SETTING` for legionella), legionella interval =
    bits `0x0100`–`0x0800` in `MODBUS_CON_LEGIO_SETTING`.
  - Cross-checked against the checkboxes of both devices (test device
    `192.168.20.54`, SONNENBOOSTER `192.168.1.201`): matches the screenshot
    exactly.
- **Two device quirks** (not a limitation of the integration but how the
  device firmware works): "temperature for feed-in value" and "temperature
  for load setpoint" share one register
  (`MODBUS_CON_TEMPERATURE_LOAD_SETPOINT`), and all six sensor dropdowns
  write the same bits — so there is only one shared sensor. Hence one entity
  each instead of two or six.
- New: 7 switches (`switch.py`), 3 select entities (new `select.py`
  platform), 4 number entities (minimum temperature, temperature for feed-in
  value/load setpoint, temperature for heater step, legionella heat-up
  limit). Details: [05_entities.md](05_entities.md), "Temperature functions".
- Bitfield writes via read-modify-write in the coordinator
  (`async_write_wizard_flags`): reload `getwizard.json` first, change only the
  affected bits, so bits changed in the device web UI in the meantime are not
  overwritten.
- **Open point "polling of the secondary endpoints" resolved:** instead of an
  automatic interval (Andreas' preference) a new `reload_settings` button
  ("Reload settings", new `button.py` platform) reloads all secondary
  endpoints on demand.
- New doc [13_updating.md](13_updating.md) (+ DE:
  [13_aktualisieren.md](../de/13_aktualisieren.md)): how users update the
  add-on when a new GitHub version is out (HACS, manual, development setup),
  plus the release procedure for us. Decision: no custom update mechanism in
  the integration — HACS already provides one (update entity under
  "Settings"); prerequisite is a real GitHub release per version (a tag
  alone is not enough).
- **Live write test** on the test device `192.168.20.54` (with Andreas'
  explicit approval, SONNENBOOSTER not touched), via the real HA services:
  minimum temperature switch on/off (`INPUT_SETTING` `0x20dc` → `0x22dc` →
  `0x20dc`), sensor 1/0 (`0x0801` → `0x0802` → `0x0801`), legionella interval
  weekly/fortnightly (`0x0401` → `0x0201` → `0x0401`), minimum temperature
  21/20 °C, reload button. Only the expected bit changed each time; full
  `getwizard.json` comparison before/after at the end: no differences.
- **Fix found along the way:** the first attempt failed with "Server
  disconnected" (nothing written) — the POST right after the fresh GET hit a
  keep-alive connection already closed by the ESP32. `api.py`:
  `async_write_wizard` retries the POST once on `ServerDisconnectedError`
  (harmless, absolute values = idempotent). After that all steps ran
  without errors.

## 2026-10-29 — Dashboard: temperature functions + source selection

- Dashboard (`generate_dashboard.py`): new card "Temperatur-Funktionen" in the
  left column (modelled on the device web UI tile, everything directly
  operable) and a "↳ source" select under load setpoint/feed-in value.
- New `select` entities `feedin_source_select`/`setpoint_source_select`
  (`select.py`): choose the source entity for feed-in value/load setpoint
  directly in the dashboard instead of via "⋮ → Configure". They write the
  config entry's options-flow options (same setting, both ways in sync); the
  existing update listener reloads the integration and `link.py` sets up the
  link. Power entities are offered (device_class power or W/kW), excluding the
  device's own entities.
- Tested live on the test device `192.168.20.54` (Andreas' approval): source
  `sensor.solar_grid_power` selected → feed-in value follows the sensor,
  option set in the config entry; "None" → option removed, feed-in value then
  reset to the original value 0.

## 2026-10-29 — Community: forum post + HACS store request

- Project presented in the Home Assistant Community Forum (category "Share
  your Projects → Custom Integrations", English, with two screenshots):
  https://community.home-assistant.io/t/askoheat-askoma-pv-heating-element-custom-integration-local-no-cloud/1030960
- New doc [14_community.md](14_community.md) (+ DE:
  [14_community.md](../de/14_community.md)): overview of all places with link,
  date and status, the published texts (English and German), status of the
  HACS store request and a template for adding further forums. Linked from
  the README.

## 2026-10-29 — README reworked, issue templates

- README rebuilt as a landing page (feature overview, screenshots, HACS
  quick start with "My Home Assistant" button, tested devices, help,
  documentation table, English summary).
- GitHub issue forms (`.github/ISSUE_TEMPLATE/`): "Report a bug" asks for
  device model, device firmware, integration version, Home Assistant version,
  installation method and log; "Feature request" for new features or models.
  Labelled bilingually (DE/EN). Blank issues are disabled, with links to the
  forum and docs instead. GitHub only.

## 2026-10-29 — Documentation review (as of v0.10.1)

- Complete docs (DE + EN) checked against the code: all 64 entity keys are
  documented in `05_entities.md`, no broken links/anchors, DE and EN have an
  identical structure.
- Outdated passages corrected: `01_overview` (phases 1–5, current status),
  `02_api-reference` (secondary endpoints: start + button instead of "once",
  open-point paragraph resolved), `03_architecture` (folder structure, all
  modules incl. `link.py`/`time.py`/`select.py`/`button.py`, three write
  paths, data flow, coordinator decision), `05_entities` (introduction, "not
  mapped"), `04_installation`, `06_development` (release note, restart after
  version change), `12_usage` ("Konfiguration" card). `08_recreation-prompt`
  deliberately stays at the phase-1 state, with a note pointing to the
  current documents.

## 2026-10-29 — Docs with Mermaid diagrams and GitHub alerts

- New overview diagram in `03_architecture.md` ("who talks to whom?": Home
  Assistant, custom component, heating element). **Clarification:** the
  integration talks via **HTTP** (local REST/JSON API), **not** via Modbus —
  `MODBUS_*` names are only key/register names of the HTTP interface; the
  integration does not use the heating element's own Modbus interface
  (TCP/RTU).
- Data flow and write paths in `03_architecture.md` as Mermaid instead of
  ASCII, plus a sequence diagram for bit writing (read-modify-write).
- Further diagrams: phases (01), polling strategy (02), installation steps
  (04), release procedure (06), feed-in value link (10), dashboard generation
  (11), update flow (13), README overview.
- Important notes in all documents as GitHub alerts (`NOTE`, `TIP`,
  `IMPORTANT`, `WARNING`, `CAUTION`) instead of bold paragraphs.

## 2026-11-29 — v0.11.0: writing via HTTP PUT JSON

- Cloned the firmware repo `askoheat-plus-ng3` (state 6.0.bj72) and read the
  interface docs (335, 364, 387, 230). Finding: text commands via GET do not
  count as a connection for `TCP_CONNECTION` (`BROWSER CMD not connected`),
  JSON commands via PUT do (`HTTP PUT JSON connected`).
- Switch: `api.async_set_input` writes `SET_HEATER_STEP`, `LOAD_SETPOINT` and
  `LOAD_FEEDIN` via `PUT /set`; on 404/405 it falls back once to the GET
  commands (remembered per session); 503 and other errors do not trigger the
  fallback. Details: [02_api-reference.md](02_api-reference.md).
- Verified live (value `0`, harmless): 5.3.ek (`192.168.20.54`) and ANE.acn
  (`192.168.1.201`) accept `PUT /set`; ANE ignores `VERBOSE`. Afterwards
  `HTTP PUT JSON connected`. Fallback and 503 behaviour tested against a
  simulated server.
- New sensors `control_connection` and `control_connection_info`.

## 2026-11-29 — v0.12.0: permanently "connected", permanent heartbeat

- The `connected` display lasts only 22 s; keep-alive is therefore 15 s
  instead of 45 s.
- The firmware knows PTH wizard type 1039 "Home Assistant" (energy manager,
  `isEM`). As energy manager HA must send continuously (timeouts 70 s/140 s,
  firmware `831_timeout-konzept.md`). New option **Permanent heartbeat**
  (default off) also keeps sending the value `0`; details and risk (overwrites
  setpoints from other controllers) in [02_api-reference.md](02_api-reference.md).

## 2026-11-29 — v0.13.0: permanent heartbeat on by default, switch

- At Andreas' suggestion: with the "Home Assistant" wizard on the device, HA is
  the sole energy manager, so the permanent heartbeat is now on by default.
- New switch `heartbeat` (writes the config entry option, reloads the
  integration), on the dashboard in "All values", to turn it off for pure
  monitoring or another controller.

## 2026-11-29 — v0.14.0: operating mode instead of heartbeat switch

- At Andreas' request: pure monitoring, manual values without automation, and
  full energy manager (heartbeat on). Implemented as one selector
  `control_mode` (monitoring / manual / energy manager, default energy
  manager); it replaces the short-lived heartbeat switch from v0.13.0 (never
  released, the entity is cleaned from the registry).
- Dashboard: "Operating mode" card with the selector and an explanation of the
  active mode. Details: [02_api-reference.md](02_api-reference.md).

## 2026-11-29 — v0.15.0: dashboard as sections view, preview tool

- At Andreas' remark (smartphone: pictures and columns barely readable):
  rebuilt as `type: sections`, new card "Send to the ASKOHEAT+" with all send
  commands plus "All values (details)" in the control section, status tiles at
  the top, pictures only on wide screens.
- `dashboard/preview.py` (Chromium + Playwright) for screenshots; Chromium and
  Node.js are installed on the host. Visual checking against the real
  dashboard needs a long-lived access token created by the user.

## 2026-11-29 — v0.15.1: docs and images out of the integration folder

- **HACS submission accepted:** hacs/default#12952 was reviewed and merged by
  frenck. Remark (non-blocking): `docs/` and `product_pics/` sit in the
  integration folder and are copied on every installation (about 2 MB).
- Done: both moved to `docs/` in the repo root (`docs/de`, `docs/en`,
  `docs/product_pics`); `brand/` stays in the integration folder (expected
  there by Home Assistant). All relative links (README, docs, issue templates)
  adjusted and checked by script. Earlier entries of this changelog still name
  the old paths.

## 2026-11-29 — v0.15.2: docs switched to the Marketplace

- Home Assistant 2026.11 took over HACS as the **Marketplace**. Checked on the
  development HA: `custom_components/hacs` is gone, instead there is the
  `marketplace` integration with the previous data; the panel lives under
  *Settings → Marketplace* (`show_in_sidebar: false`), `/hacs` redirects.
  Sources: hacs.xyz/docs/marketplace, frenck.dev, Home Assistant's Marketplace
  docs.
- The HACS submission (hacs/default#12952) was merged on 2026-11-02, so the
  custom repository is no longer needed. Installation, updating, README and
  community page revised accordingly (see
  [04_installation.md](04_installation.md)).
- On the development HA the Marketplace shows our project as "Not installed"
  because `custom_components/askoheat_plus` is a symlink to the project folder
  there. Don't click *Install* there, the Marketplace would write into the git
  repo through the symlink.

## Open points (TODO)

As of 2026-11-29.

**Done:** listing in the HACS default catalog (hacs/default#12952, merged
2026-11-02); docs and images moved out of the integration folder (v0.15.1);
docs switched to the Marketplace (v0.15.2).

**Still to do (Andreas):**

- **Forum:** replace the first post with the text from
  [14_community.md](14_community.md) (upload the new images), then post the short
  follow-up reply.
- **GitHub description:** the *About* box still says "…Home Assistent AddOn",
  change it to "integration".
- **Push:** the local commit with the ASKOMA note in the README and the "Tested"
  section is not yet on GitLab/GitHub.
- **Token** `/root/.ha_token` (for `dashboard/preview.py`): delete it in Home
  Assistant once the dashboard adjustments are finished.

**Open questions / ideas:**

- **Restart and permanent heartbeat:** after a Home Assistant restart the
  integration no longer knows the last set value. Without a link it only sends
  again once someone sets a value; a value set by hand expires on the device
  after 60 s. Check whether the last value should be restored.
- **Link (feed-in value/load setpoint) in operation:** watch it over a longer
  time with a real meter on the test heating element (192.168.20.54).
- **Monitoring:** blocks heater step, load setpoint, feed-in value and emergency
  mode, not the installer settings (temperature functions). Decide whether that
  stays.
- **Dashboard:** tablet view and the second device view not looked at yet; texts
  like "vor 18 seconds" and "none (current 18 °C)" come in English from Home
  Assistant or the device.
- **Test the install path:** try the real route via the Marketplace once on a
  separate Home Assistant (here the integration is a symlink, do not click
  *Install* there).
- **Test rule:** tests only on the test heating element 192.168.20.54; the real
  heating element (192.168.1.201) is set to monitoring and is not touched. The
  entries of 29.11. in this changelog and in the API reference still name both
  addresses, possibly shorten to "checked on the test device".

**Deferred:**

- **Relay counters/balance** (`STATUS_FLAGS.HEATER_1_RELAY` etc.) not yet mapped
  as individual sensors — free-text parsing deliberately postponed.
- **Lockout (`128`) / direct heater-step paths (`0`–`19`):** not mapped as own
  entities, only the regular target heater step.

## 2026-12-04 — v0.16.0: the dashboard ships with the integration

- Trigger: on the first Marketplace install (at a friend of Andreas'), the
  integration worked but the dashboard was missing. The Marketplace only
  installs `custom_components/askoheat_plus/`; the dashboard YAML, the
  `configuration.yaml` entry and the images in `www/` only existed on
  Andreas' system.
- Fix: `dashboard.py` registers the dashboard as a Lovelace panel
  (`/askoheat-plus`) with a `LovelaceConfig` subclass that builds the config
  from the entity registry on every request (`dashboard_views.py`, logic from
  the former `generate_dashboard.py`). Images live in `images/` and are served
  via a static path.
- Decision: internal Lovelace API instead of a custom JavaScript card — far
  less code; errors are caught and only logged.
- On startup with two devices, the second one mistook the dashboard just
  created by the first for a foreign one (log warning) → setup serialized
  with an `asyncio.Lock`.
- Andreas' system: `lovelace:` block removed from `configuration.yaml`.

## v0.16.1

- **v0.16.1 (2026-12-04):** The energy-manager heartbeat now survives restarts and reloads (RestoreEntity). Previously, after a restart without a linked source, HA sent nothing, the device dropped to "not connected" and switched off after 70 s. Fallback without a stored value: heater step with the device's current value (else 0).
