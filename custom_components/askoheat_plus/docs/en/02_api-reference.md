# 02 — API reference

*[Deutsche Version](../de/02_api-referenz.md) (primary, authoritative)*

Source: manufacturer docs "ASKOHEAT+ JSON" and "Askoheat+ Steuerung via REST
API" (Askoma Confluence export, handed to the project as an attachment), plus
a real sample dump of all endpoints from one of Andreas' own devices
(`b4:8a:0a:49:5b:9c`, IP `.53` in the dump; the test device for this
integration is `192.168.20.54`).

For the meaning of the individual bits in the status/error fields
(`MODBUS_VAL_STATUS`, `MODBUS_VAL_STATUS_EXTENDED`, `MODBUS_VAL_ERROR_STATUS`,
...) see the dedicated reference [09_modbus-status-flags.md](09_modbus-status-flags.md)
(source: official Modbus register documentation).

Basics: all endpoints are plain, **unauthenticated** `GET` requests to
`http://<host>/<endpoint>`, response is JSON. There are dozens of endpoints
(`getall.json`, `_values.json`, `getcon.json`, `getsenec.json`, ...) — this
integration deliberately uses only a subset, see below.

## Polling strategy (protecting the ESP32)

> [!IMPORTANT]
> The ASKOHEAT+ runs on an ESP32. The device's own web UI polls its "home" page
> every 2 seconds according to the manufacturer docs — so that's the reference
> point for "safe". This integration is deliberately much more conservative:

| Endpoint | Use | Interval |
|---|---|---|
| `gethome.json` | Main poll: device master data + live values + setpoints + status/relays in one response | Coordinator interval, default **30s**, configurable 10–300s |
| `getwizard_status.json` | Connection diagnostics (TCP/RTU/SENEC/SMA) | at startup and via the "Reload settings" button |
| `gettemperature_calibration.json` | precise temperature values (2 decimal places) + calibration offsets | at startup and via the "Reload settings" button |
| `getreg.json` | installation data (`EXTRA.*`: PV peak, battery size, buffer storage) | at startup and via the "Reload settings" button |
| `getwizard.json` | full config dump (large) — reference/diagnostics | at startup and via the "Reload settings" button |

**Secondary endpoints:** are deliberately not polled regularly but loaded when
the integration starts and on demand via the "Reload settings" button
(`button.py`, `coordinator.async_reload_secondary`). An automatic interval
was dropped so as not to burden the ESP32 further; after a write through
Home Assistant the local state is current immediately anyway — see
[07_changelog.md](07_changelog.md).

```mermaid
flowchart LR
    subgraph REG["Regularly"]
        T["Coordinator interval<br/>default 30 s, adjustable 10 to 300 s"] --> G["gethome.json"]
    end
    subgraph SEL["Rarely"]
        S["Integration start"] --> SEC["getwizard.json, getwizard_status.json,<br/>gettemperature_calibration.json, getreg.json"]
        B["Reload settings button"] --> SEC
    end
```

## Why exactly these 5 endpoints

Scoped down at Andreas' request, because `gethome.json` (the data source for
the device's own "Home" page) already contains almost everything needed for
an overview — and the remaining four each deliver targeted extra info that
`gethome.json` doesn't have (calibration, connection diagnostics, installation
metadata, full raw configuration).

## `gethome.json` — structure (excerpt, relevant fields)

```
TYPE
ASKOHEAT_PLUS_INFO.
    DEVICEID                  # MAC-style ID, used as unique_id
    ARTICLE_NAME / ARTICLE_NUMBER / SERIAL_NUMBER
    HARDWARE_VERSION / SOFTWARE_VERSION
    HEATER_1_POWER..HEATER_6_POWER, NUMBER_OF_STEPS, NUMBER_OF_HEATER, MAX_POWER
    ERROR_STATUS               # "fine" or an error text
    LEGIO_INFO                 # "disabled" or a status text
ACTUAL_VALUES.
    ACTUAL_HEATER_STEP         # current heater step (number)
    ACTUAL_HEATER_LOAD         # current power in watts (plain number)
    ACTUAL_HEATER_LOAD_WATTS   # same info as text ("0 watts")
    ACTUAL_TEMPERATURE_LIMIT   # text, e.g. "none (current 25 °C)"
    TEMP_SENSOR_0..4           # text with unit, e.g. "25 °C" / "not connected"
    PUMP_OUTPUT                # "active" / "not active"
SET_INPUTS.
    SET_HEATER_STEP, SET_LOAD_SETPOINT, SET_LOAD_FEEDIN   # setpoints (relevant to phase 2)
STATUS_FLAGS.
    ERROR, EMERGENCY_MODE, HEATER_DISABLED, RELAYBOARD_CONNECTED, CURRENT_FLOW, ...
    HEATER_1_RELAY..HEATER_6_RELAY   # free text "off (1x on today) (saldo +135393 used 0)"
```

Fields like `"0 watts"`, `"25 °C"` are **text with an appended unit** — the
integration reads them via a generic number extractor
(`api.extract_number`, regex `-?\d+(?:[.,]\d+)?`), not via string splitting.

## Setting values (inline commands, implemented since phase 2)

Since firmware 4.6.2, values can be set via GET on a URL-encoded JSON
structure, e.g. `curl 'http://askoheat.local/%7B%22MODBUS_CMD_SET_HEATER_STEP%22:%223%22%7D'`
(equivalent to `{"MODBUS_CMD_SET_HEATER_STEP":"3"}`). This integration
instead uses the more legible path endpoints with a query parameter
recommended in the manufacturer docs ("Askoheat+ Steuerung via REST API",
section "Hilfsmittel zur Installation") — less fragile than URL-encoded JSON
in the path:

| Number entity | Endpoint | Equivalent to |
|---|---|---|
| Target heater step | `heater%20step?value=x` | `MODBUS_CMD_SET_HEATER_STEP` |
| Load setpoint | `load%20setpoint?value=nnn` | `MODBUS_CMD_LOAD_SETPOINT_VALUE` |
| Feed-in value | `load%20feedin?value=nnn` | `MODBUS_CMD_LOAD_FEEDIN_VALUE` |

Implemented in `api.py` (`AskoheatApiClient.async_send_command`) and
`number.py` (`AskoheatNumber.async_set_native_value`).

### Preferred path since v0.11.0: HTTP PUT with JSON

The three values are preferably written with `PUT http://<IP>/set` and
`Content-Type: application/json` (`AskoheatApiClient.async_set_input` →
`async_put_json`). Reason: the device counts a JSON heating command as a
connection (`MODBUS.TCP_CONNECTION` = `HTTP PUT JSON connected`), whereas a
text command via GET only shows as `BROWSER CMD not connected`.

| Number entity | JSON field | GET fallback |
|---|---|---|
| Target heater step | `SET_HEATER_STEP` | `heater%20step?value=x` |
| Load setpoint | `LOAD_SETPOINT` | `load%20setpoint?value=nnn` |
| Feed-in value | `LOAD_FEEDIN` | `load%20feedin?value=nnn` |

- Body e.g. `{"SET_HEATER_STEP": "5", "VERBOSE": "off"}`, values as text.
  `VERBOSE: off` shortens the reply to `OK` (older firmware, e.g. ANE, ignores
  it and returns `getcmd.json`; both are HTTP 200 and discarded).
- **Fallback:** if the device answers `PUT /set` with 404 or 405 (firmware
  without `/set`), the client switches to the GET commands for the session
  (`put_supported` = `False`). Other errors (e.g. 503 "UPDATE IN PROGRESS")
  do **not** trigger the fallback but show an error in the UI.
- The keep-alive also runs for PUT (values still expire), every 15 s since v0.12.0 instead of 45 s, see below.
- Verified live on 2026-11-29 against 5.3.ek and ANE.acn: both answer 200 and
  afterwards show `HTTP PUT JSON connected`. Emergency mode (`on`/`off`) has no
  PUT equivalent and stays GET.

There are also **parameter-less** commands that correspond exactly to the
physical button on the device — no `?value=`, no 60s revert (the device
keeps the state until the next press, like a real button):

| Switch entity | Endpoint (on) | Endpoint (off) |
|---|---|---|
| Emergency mode | `on` | `off` |

Implemented in `api.py` (`AskoheatApiClient.async_send_bare_command`) and
`switch.py` (`AskoheatSwitch`).

> [!IMPORTANT]
> **automatic revert after 60 seconds, prevented via keep-alive:**
> according to the manufacturer docs, the Askoheat+ automatically clears a
> value set this way after 60 seconds if it isn't resent by a (or another)
> controlling device — the device **explicitly expects** a continuously
> controlling device. Unlike read polling (see "Polling strategy" above),
> periodically resending here is manufacturer-intended behavior, not an extra
> risk for the ESP32.

Each number entity (`number.py`) therefore remembers the last value it sent
and automatically resends it via `async_track_time_interval` every
`NUMBER_KEEPALIVE_INTERVAL` (default **15 seconds**, safely under the 60s
window) — for as long as the value is `≠ 0`. If the value is set to `0` (or
the entity is removed/the integration unloaded), the keep-alive stops
immediately. A value set through Home Assistant therefore stays active until
explicitly changed — no manual repetition/automation needed just to keep it
alive. For the automatic **source** of the feed-in value (e.g. from a
meter/inverter) see [10_automation.md](10_automation.md).

### Operating mode: monitoring, manual, energy manager (since v0.14.0)

The device shows `HTTP PUT JSON connected` only if a JSON heating command
arrived within the last **22 s**; the keep-alive therefore sends every **15 s**
(previously 45 s). If the device's PTH wizard is set to **"Home Assistant"**
(type 1039), HA is its energy manager and must send continuously: without a
setpoint the device switches the heater off after
`COMMUNICATION_TIMEOUT_HEATER_OFF` (default 70 s) and restarts after
`COMMUNICATION_TIMEOUT_RESET` (default 140 s). The value `0` is valid for the
feed-in value ("grid balanced") and must therefore be resent as well.

How far HA controls is set by the **operating mode** (selector "Operating mode"
on the device page and at the top of the dashboard, or the options flow).
Default: energy manager.

| Mode | Key | Behaviour |
|---|---|---|
| Monitoring | `monitoring` | HA only reads. Writing heater step, load setpoint, feed-in value and emergency mode is rejected with an error, no keep-alive, links are idle. Another controller (Modbus) is left undisturbed. |
| Manual | `manual` | HA only sends what the user sets. Non-zero values are held by the keep-alive (otherwise they expire after 60 s), `0` is not resent. Links are idle, nothing changes automatically. |
| Energy manager | `energy_manager` | HA controls everything: links are active, the last set value is resent every 15 s even at `0` (permanent heartbeat). |

- In all modes, sending only starts once HA itself has set a value or the link
  has synced at startup.
- Switching reloads the integration (config entry options, like the source
  selectors). Previously sent values expire on the device after at most 60 s.
- The chosen link sources stay stored and take effect again in energy manager mode.
- Installer settings (temperature functions, time windows, `POST /server1/`)
  are not control and remain editable in all modes.
- Implementation: `const.py` (`get_control_mode`), `number.py`
  (`_keepalive_wanted`, lock in monitoring), `switch.py` (emergency mode),
  `link.py`, `select.py` (`AskoheatControlModeSelect`).


Value ranges of the number entities: target heater step `0`–`NUMBER_OF_STEPS`
(dynamic from the device, fallback 19), load setpoint `0`–`MAX_POWER`
(dynamic, fallback 20000 W), feed-in value `-32768`–`32767` (int16 range,
negative = feed-in/surplus, positive = draw).

## Writing installer settings (`POST /server1/`, since phase 4)

Settings other than the three inline commands above (legionella protection,
low tariff, feed-in window, heat pump request, auto heater-off, auto
reboot — the same fields also returned by `getwizard.json` and shown by the
device's own web UI under `extended.html`) are **not** set via the inline
command endpoints, but through a separate POST endpoint.

Found by analyzing the device's own JavaScript files (`Jbootloader.js`:
`xBASEURL="/server1/"`; `Jxfunc.js`:
`sendBatchChanges`/`sendPayloadOnce`/`sendDataOnly`) and **verified live
against the test device** (with Andreas' explicit authorization, since `.54`
is his test device):

```
POST http://<host>/server1/
Content-Type: application/json
Body: {"<WIZARD_KEY>": "<VALUE>"}
```

Confirmed behavior:

- **Pure merge, no replace:** only the keys given in the body change, every
  other value in `getwizard.json` stays untouched. Verified via a full
  before/after diff of every field after a no-op write (`AUTO_REBOOT_HOUR`
  written back unchanged) — the only difference was the naturally ticking
  `SOFTWARE_UPDATE` countdown text.
- **No 60s revert:** unlike the inline commands above, values set this way
  persist permanently. Verified by setting, waiting 65s, then re-reading —
  the value was still there. No keep-alive needed for these entities.
- The response is the full, updated `getwizard.json` dump (not just an echo
  of the sent fields) — `AskoheatWizardNumber`/`AskoheatWizardTime` use this
  to update `coordinator.secondary.wizard` immediately, without waiting for
  the next poll.
- Values are sent as JSON **strings** (even plain numbers, e.g. `"3"` not
  `3`) — matching the format the device itself uses when returning them in
  `getwizard.json`.

Implemented in `api.py` (`AskoheatApiClient.async_write_wizard`), `number.py`
(`AskoheatWizardNumber`) and `time.py` (`AskoheatWizardTime`). Entity list:
[05_entities.md](05_entities.md). Communication timeout is deliberately kept
read-only, see there.

Andreas' note: not every value has this readable REST path — some are
instead set via `curl 'http://<host>/{"<VARIABLE>":"<VALUE>"}'` (JSON
directly in the URL path, no `/server1/` prefix). For every installer
setting mapped in this integration so far, though, `POST /server1/` has
confirmed to be a working, consistent path.

## Privacy note on `getreg.json`

Besides `EXTRA.*` (installation data), `getreg.json` also contains
`USER_CONTACT.*` and `INSTALLER_CONTACT.*` with real names, phone number and
email address. This integration does read this endpoint, but **deliberately
only maps `EXTRA.*`** as entities — the contact fields never end up in the
recorder history.
