# 05 — Entity reference

*[Deutsche Version](../de/05_entities.md) (primary, authoritative)*

Sensors and binary sensors are purely display entities (read-only).
`source` says which endpoint the value comes from — `home` is polled
regularly, all others at startup and via the "Reload settings" button (see
[02_api-reference.md](02_api-reference.md)). The sections below (`number`,
`time`, `switch`, `select`, `button`) are **writable**/operable.

## Sensors (`sensor.py`)

| Key | Name (EN) | source | Path | Unit/device class | Enabled by default |
|---|---|---|---|---|---|
| `heater_step` | Heater step | home | `ACTUAL_VALUES.ACTUAL_HEATER_STEP` | number | yes |
| `heater_load` | Heater load | home | `ACTUAL_VALUES.ACTUAL_HEATER_LOAD` | W, power | yes |
| `temperature_sensor_0` | Temperature | home | `ACTUAL_VALUES.TEMP_SENSOR_0` | °C, temperature | yes |
| `temperature_sensor_1`..`4` | Temperature sensor 1..4 | home | `ACTUAL_VALUES.TEMP_SENSOR_1`..`4` | °C, temperature | **determined live** — enabled as soon as the probe reports a value (neither "not connected" nor the `9999` sentinel), see below |
| `temperature_limit_info` | Temperature limit | home | `ACTUAL_VALUES.ACTUAL_TEMPERATURE_LIMIT` | text | yes |
| `error_status` | Device status | home | `ASKOHEAT_PLUS_INFO.ERROR_STATUS` | text | yes |
| `legio_info` | Legionella protection | home | `ASKOHEAT_PLUS_INFO.LEGIO_INFO` | text, diagnostic | yes |
| `last_update` | Last update | coordinator | — (coordinator timestamp, no JSON path) | timestamp, diagnostic | yes |
| `article_name` | Article name | home | `ASKOHEAT_PLUS_INFO.ARTICLE_NAME` | text, diagnostic | no |
| `article_number` | Article number | home | `ASKOHEAT_PLUS_INFO.ARTICLE_NUMBER` | text, diagnostic | no |
| `serial_number` | Serial number | home | `ASKOHEAT_PLUS_INFO.SERIAL_NUMBER` | text, diagnostic | no |
| `software_version` | Software version | home | `ASKOHEAT_PLUS_INFO.SOFTWARE_VERSION` | text, diagnostic | no |
| `hardware_version` | Hardware version | home | `ASKOHEAT_PLUS_INFO.HARDWARE_VERSION` | text, diagnostic | no |
| `device_family` | Device family | home | derived from `ASKOHEAT_PLUS_INFO.HARDWARE_VERSION` (prefix) | text, diagnostic | no |
| `max_power` | Max. power | home | `ASKOHEAT_PLUS_INFO.MAX_POWER` | W, diagnostic | no |
| `number_of_heater` | Number of heaters | home | `ASKOHEAT_PLUS_INFO.NUMBER_OF_HEATER` | number, diagnostic | no |
| `number_of_steps` | Number of heater steps | home | `ASKOHEAT_PLUS_INFO.NUMBER_OF_STEPS` | number, diagnostic | no |
| `temperature_precise` | Temperature (precise) | temperature_calibration | `TEMPERATURE_0.VALUE` | °C, 2 decimal places, diagnostic | yes |
| `control_mode` | Operating mode | config entry options (`control_mode`, default `energy_manager`) | `monitoring` / `manual` / `energy_manager`; also on dashboard | — |
| `control_connection` | Control connection | home | `MODBUS.TCP_CONNECTION` | text, diagnostic (e.g. `HTTP PUT JSON connected`) | yes |
| `control_connection_info` | Control connection (details) | home | `MODBUS.TCP_CONNECTION_INFO` | text, diagnostic | no |
| `tcp_connection` | Modbus TCP connection | wizard_status | `MODBUS_INFO.TCP_CONNECTION` | text, diagnostic | no |
| `rtu_connection` | Modbus RTU connection | wizard_status | `MODBUS_INFO.RTU_CONNECTION` | text, diagnostic | no |
| `pv_peak` | PV peak power | registration | `EXTRA.PV_PEAK` | number, diagnostic | no |
| `battery_size` | Battery size | registration | `EXTRA.BATTERY` | number, diagnostic | no |
| `communication_timeout_heater_off` / `communication_timeout_reset` | Communication timeout (heater off/reset) | wizard | `COMMUNICATION_TIMEOUT_HEATER_OFF`/`_RESET` | number (unit unconfirmed), diagnostic | no |

> [!NOTE]
> **Note on the `communication_timeout_*` sensors:** deliberately kept
> read-only (Andreas' explicit request) — a wrong value here could break
> device communication. All other installer settings originally listed here
> (legionella protection, low tariff, feed-in window, heat pump request, auto
> heater-off, auto reboot) are now writable `number`/`time` entities, see the
> corresponding sections below.

`getwizard.json` (the full installer config dump, source for `source:
wizard`) is, like the other secondary endpoints, loaded when the integration
starts and via the "Reload settings" button. After a write through one of the `number`/`time`
entities documented below, though, the local cache is updated immediately
with the device's full response — so the values are only stale if the
setting was instead changed directly via the device's own web UI
(`extended.html`) without going through Home Assistant.

## Binary sensors (`binary_sensor.py`)

| Key | Name (EN) | Path (in `gethome.json`) | Device class | "on" means |
|---|---|---|---|---|
| `pump_output` | Pump | `ACTUAL_VALUES.PUMP_OUTPUT` | — | pump is running |
| `heater_disabled` | Heater locked | `STATUS_FLAGS.HEATER_DISABLED` | problem | heater is locked |
| `relayboard_connected` | Relay board connected | `STATUS_FLAGS.RELAYBOARD_CONNECTED` | connectivity, diagnostic | relay board connected |
| `current_flow` | Current flow | `STATUS_FLAGS.CURRENT_FLOW` | —, diagnostic | current flow detected |

## Number entities (`number.py`, phase 2 — writable)

Show the current setpoint (`SET_INPUTS.*` from `gethome.json`) **and** set
it on change via HTTP PUT with JSON on `/set` (falling back to the
inline-command endpoints documented in
[02_api-reference.md](02_api-reference.md) on older firmware). **Built-in keep-alive:** as long
as the set value is `≠ 0`, it's automatically resent every 15s so it doesn't
fall victim to the device's 60s revert — no manual resending needed. At `0`
the keep-alive stops, except in the **energy manager** operating mode, where
`0` is resent as well; in **monitoring** nothing is written at all (see
[02_api-reference.md](02_api-reference.md), section "Operating mode").

| Key | Name (EN) | Command endpoint | Range | Unit |
|---|---|---|---|---|
| `heater_step_target` | Target heater step | `heater%20step` | `0`–`NUMBER_OF_STEPS` (dynamic) | — |
| `load_setpoint` | Load setpoint | `load%20setpoint` | `0`–`MAX_POWER` (dynamic) | W |
| `load_feedin` | Feed-in value | `load%20feedin` | `-32768`–`32767` | W |

Replace the earlier, read-only diagnostic sensors `set_heater_step` and
`set_load_feedin` from phase 1 (removed to avoid duplicate entities for the
same value — see [07_changelog.md](07_changelog.md)).

Setting a value manually (via slider/input field in the UI) works
independently of whether an entity is additionally linked — every path
uses the same `number.set_value` service, there's no separate "automatic
mode". `load_feedin` and `load_setpoint` can also be linked directly to
any other entity via the integration's options flow ("⋮ → Configure"), see
[10_automation.md](10_automation.md).

## Number entities: installer settings (`number.py`, writable)

In addition to the three control entities above: writable installer
settings from `getwizard.json`, written via `POST /server1/` (see
[02_api-reference.md](02_api-reference.md), "Writing installer settings").
**No keep-alive needed** — unlike the SET_INPUTS values above, these values
don't revert after 60s (verified live against the test device, see
[07_changelog.md](07_changelog.md)).

| Key | Name (EN) | Wizard key | Range | Unit |
|---|---|---|---|---|
| `legio_target_temperature_set` | Legionella protection target temperature | `MODBUS_CON_LEGIO_TEMPERATURE` | 20–95 | °C |
| `low_tariff_target_temperature_set` | Low tariff target temperature | `MODBUS_CON_TEMPERATURE_LOW_TARIFF` | 20–95 | °C |
| `heat_pump_request_on_step_set` / `heat_pump_request_off_step_set` | Heat pump request on/off step | `MODBUS_CON_HEAT_PUMP_REQUEST_ON/OFF_STEP` | `0`–`NUMBER_OF_STEPS` (dynamic) | — |
| `heat_pump_request_target_temperature_set` | Heat pump request target temperature | `MODBUS_CON_TEMPERATURE_HEAT_PUMP_REQUEST` | 20–95 | °C |
| `auto_heater_off_timeout_set` | Auto heater-off timeout | `MODBUS_CON_AUTO_HEATER_OFF_MINUTES` | 0–1440 | min |
| `legio_heatup_limit_set` | Legionella protection heat-up limit | `MODBUS_CON_LEGIO_HEATUP_MINUTES` | 0–1440 | min |
| `minimum_temperature_set` | Minimum temperature | `MODBUS_CON_TEMPERATURE_MINIMUM` | 0–95 | °C |
| `load_temperature_set` | Temperature for feed-in value/load setpoint | `MODBUS_CON_TEMPERATURE_LOAD_SETPOINT` | 20–95 | °C |
| `heater_step_temperature_set` | Temperature for heater step | `MODBUS_CON_TEMPERATURE_SET_HEATER_STEP` | 20–95 | °C |

All classified as `entity_category: config` (shown under "Configuration" in
the UI, not in the regular entity list).

## Time entities: installer time windows (`time.py`, writable)

Time-of-day installer settings, also written via `POST /server1/`. The
device stores times internally as separate hour/minute fields — the entity
transparently combines/splits these into a single `time` value.

| Key | Name (EN) | Wizard key (hour/minute) |
|---|---|---|
| `legio_activation_time_set` | Legionella protection start time | `MODBUS_CON_LEGIO_ACTIV_TIME_HOUR`/`_MINUTE` |
| `low_tariff_start_time_set` / `low_tariff_end_time_set` | Low tariff start/end | `MODBUS_CON_LOW_TARIFF_START/END_TIME_HOUR`/`_MINUTE` |
| `feedin_window_start_time_set` / `feedin_window_end_time_set` | Feed-in window start/end | `MODBUS_CON_USE_FEEDIN_START/END_TIME_HOUR`/`_MINUTE` |
| `auto_reboot_time_set` | Auto reboot time | `AUTO_REBOOT_HOUR`/`AUTO_REBOOT_MINUTE` |

## Temperature functions (`switch.py`/`select.py`, writable)

Fully maps the **"Temperatur Funktionen"** (temperature functions) tile of the
device's web UI (`extended.html`): per row an "enabled" switch, the target
temperature (number entities above), the sensor selection and, where
applicable, the time window (time entities above). Plus the legionella
protection from the same tile.

The "enabled" checkboxes and sensor selections are not separate values on
the device but individual **bits** in shared registers (bit layout
reconstructed from `Jextended.js` of the device web UI and cross-checked
against the checkboxes of both devices). When writing, the integration
therefore first reloads `getwizard.json` and changes only the affected bit
(read-modify-write); all other bits stay unchanged — exactly like the device
web UI itself.

| Row in the device UI | Switch (key) | Register / bit | Temperature | Time window |
|---|---|---|---|---|
| Heat pump request or emergency mode | `heat_pump_request_enabled` | `MODBUS_CON_INPUT_SETTING` / `0x0080` | `heat_pump_request_target_temperature_set` | — |
| Heat to minimum temperature | `minimum_temperature_enabled` | `MODBUS_CON_INPUT_SETTING` / `0x0200` | `minimum_temperature_set` | — |
| Heat during low tariff | `low_tariff_enabled` | `MODBUS_CON_INPUT_SETTING` / `0x0100` | `low_tariff_target_temperature_set` | `low_tariff_start/end_time_set` |
| Temperature for feed-in value | `feedin_temperature_enabled` | `MODBUS_CON_INPUT_SETTING` / `0x0004` | `load_temperature_set` ¹ | `feedin_window_start/end_time_set` |
| Temperature for load setpoint | `setpoint_temperature_enabled` | `MODBUS_CON_INPUT_SETTING` / `0x0008` | `load_temperature_set` ¹ | — |
| Temperature for set heater step | `heater_step_temperature_enabled` | `MODBUS_CON_INPUT_SETTING` / `0x0010` | `heater_step_temperature_set` | — |
| Legionella protection | `legio_enabled` | `MODBUS_CON_LEGIO_SETTING` / `0x8000` | `legio_target_temperature_set` | start time `legio_activation_time_set`, heat-up limit `legio_heatup_limit_set` |

> [!NOTE]
> ¹ **One shared value, due to the device:** the device has only **one**
> register for "temperature for feed-in value" and "temperature for load
> setpoint" (`MODBUS_CON_TEMPERATURE_LOAD_SETPOINT`); the device web UI merely
> shows the same field in two rows. Changing it in one row changes the other
> as well.

### Select entities (`select.py`)

| Key | Name (EN) | Register / bits | Options |
|---|---|---|---|
| `temperature_sensor_select` | Temperature functions sensor | `MODBUS_CON_TEMPERATURE_SETTING` / `0x0001`–`0x0010` | Internal sensor 0, external sensor 1–4 |
| `legio_sensor_select` | Legionella protection sensor | `MODBUS_CON_LEGIO_SETTING` / `0x0001`–`0x0010` | Internal sensor 0, external sensor 1–4 |
| `legio_interval_select` | Legionella protection interval | `MODBUS_CON_LEGIO_SETTING` / `0x0100`–`0x0800` | Daily, weekly, fortnightly, monthly |

> [!NOTE]
> **One shared sensor, due to the device:** in the device web UI each of the
> six temperature functions has its own sensor dropdown, but they all write the
> same bits — so there is only **one** sensor for all temperature functions
> (only legionella protection has its own). Bits `0x0800`–`0x8000` of the same
> register belong to the buffer charging pump and are left untouched.

### Link selection (`select.py`)

| Key | Name (EN) | Options-flow key |
|---|---|---|
| `feedin_source_select` | Feed-in value source | `feedin_source_entity_id` |
| `setpoint_source_select` | Load setpoint source | `setpoint_source_entity_id` |

Choose the source entity for automatically taking over the feed-in value/
load setpoint directly in the dashboard instead of via "⋮ → Configure". Same
setting as there, see [10_automation.md](10_automation.md).

## Button: reload settings (`button.py`)

| Key | Name (EN) |
|---|---|
| `reload_settings` | Reload settings |

The installer settings (`getwizard.json`, `getwizard_status.json`,
`gettemperature_calibration.json`, `getreg.json`) are deliberately **not**
polled regularly, to avoid loading the device's ESP32 — only at integration
startup and when this button is pressed. Useful after changing something
directly in the device web UI. Values written via Home Assistant are current
immediately and don't need the button.

## Switch entity (`switch.py`)

| Key | Name (EN) | Path (display) | On command | Off command |
|---|---|---|---|---|
| `emergency_mode` | Emergency mode | `STATUS_FLAGS.EMERGENCY_MODE` | `on` | `off` |

Corresponds to the physical button on the device (`on`/`off` endpoints with
no parameters, see [02_api-reference.md](02_api-reference.md)) — **no**
60s revert, so no keep-alive needed, unlike the number entities above.
Replaces the same-named, read-only binary sensor from phase 1 (same reason
as the number entities: display + control in one).

## Diagnostic/configuration entities disabled by default

Pure master data (article number, serial number, version numbers, PV peak,
connection diagnostics) is **disabled** by default
(`entity_registry_enabled_default=False`) so the entity list stays clear
day-to-day. Each can be enabled any time in the entity settings.

**Special case `temperature_sensor_1`..`4`:** here the default isn't set
statically but determined live at each setup from the device's current
value — a probe is "enabled" unless it reports `"not connected"` or the
numeric sentinel `9999`. Already-registered, previously disabled sensors
are automatically re-enabled as soon as they report a value live (no
removing/re-adding needed). See `sensor.py`
(`_resolve_temp_sensor_defaults`, `_reenable_now_connected_temp_sensors`).

## Deliberately not mapped

- Free-text relay counters (`STATUS_FLAGS.HEATER_1_RELAY` etc., format
  `"off (1x on today) (saldo +135393 used 0)"`) — too fragile to parse for v1.
- `USER_CONTACT.*` / `INSTALLER_CONTACT.*` from `getreg.json` — personal
  data, deliberately not mapped as an entity/recorder history.
- The rest of the `getwizard.json` dump: only the settings listed in this
  document are entities. Not mapped are e.g. network, Modbus/SENEC settings
  and the communication timeouts (readable only, deliberately not writable).
  Overview in [02_api-reference.md](02_api-reference.md).
- Direct heater-step paths (`0`–`19`) and `128` (grid-lock/emergency stop)
  as separate `button` entities — the "target heater step" `number` entity
  covers the regular use case, grid-lock is a later idea.
