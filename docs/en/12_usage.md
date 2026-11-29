# 12 — Using the integration

*[Deutsche Version](../de/12_bedienung.md) (primary, authoritative)*

A short guided tour with screenshots through the places you deal with day to
day: the dashboard (also on a smartphone), the operating mode, the device
page, reconfiguration, and linking to a meter. (The screenshots show the
German interface.)

## Dashboard

![Dashboard](../product_pics/HA_AH_Ausschnitt_Dashboard.png)

The automatically generated dashboard view (see
[11_dashboard.md](11_dashboard.md)) — one view per device, reached via the
heating-element icon in the sidebar. On the desktop there are three columns:

- **Left, status and control:** tiles at the top with temperature, heating
  power, heater step, device status and the **control connection** (shows
  `HTTP PUT JSON connected` as long as Home Assistant keeps sending setpoints
  to the device). Below: the **operating mode**, the card **"Send to the
  ASKOHEAT+"** (target heater step, load setpoint, feed-in value, their
  sources and the emergency mode) and **"All values (details)"**.
- **Middle:** temperature history, heating power and the temperature functions.
- **Right:** heating-element and meter-cabinet pictures with live values.

### On a smartphone

![Dashboard on a smartphone](../product_pics/HA_AH_Dashboard_Smartphone.png)

On narrow screens the sections stack: first the tiles and the controls, then
history and temperature functions. The labelled pictures are hidden there
because the labels would hardly be readable; the tiles show the same values.

## Operating mode: how far does Home Assistant control?

The **"Operating mode"** selector is at the top of the dashboard, on the device
page and in the "Configure" dialog. There are three levels:

| Operating mode | What does Home Assistant do? | When useful? |
|---|---|---|
| **Monitoring** | Read only. Never writes to the ASKOHEAT+, not even emergency mode. Links are idle. | Another controller (e.g. via Modbus) is in charge, Home Assistant should only display. |
| **Manual** | Only sends values you set yourself. Non-zero values are held (otherwise they expire after 60 s), 0 is not sent. Links are idle. | You want to test or control by hand without anything changing automatically. |
| **Energy manager** (default) | Controls everything: links active, the last set value is sent every 15 s, even at 0. | The ASKOHEAT+ has the PTH wizard **"Home Assistant"** selected and Home Assistant is the sole energy manager. |

> [!IMPORTANT]
> As energy manager Home Assistant must send **continuously**. If it stops, the
> ASKOHEAT+ switches the heater off after 70 s and restarts after 140 s
> (default times). The integration therefore also keeps sending the value 0 in
> this mode. If Home Assistant is only used for monitoring, switch to
> **Monitoring**.

Switching reloads the integration briefly. Previously sent values expire on the
device after at most 60 s. The temperature functions (installer settings)
remain editable in all modes, they do not count as control. Technical
details: [02_api-reference.md](02_api-reference.md), section "Operating mode".

## Device page (controls & sensors)

![Device page](../product_pics/HA_AH_Ausschnitt_Einstellungen.png)

The device page Home Assistant generates automatically — reached via
**Settings → Devices & services → ASKOHEAT+**, then click the device name
(e.g. "SONNENBOOSTER 5,2 kW"). Home Assistant groups the entities by domain
on its own: the "Steuerung" (controls) card shows the **operating mode**, the
writable `number` entities (feed-in value, load setpoint, target heater step)
and the emergency-mode switch; the "Sensoren" card shows the read-only values
(device status, heater load, heater step, pump, ...); the "Konfiguration"
(configuration) card shows the installer settings (temperature functions,
time windows, legionella protection, sources for feed-in value/load
setpoint, "Reload settings" button). No custom UI from
this integration — plain stock Home Assistant behavior.

> [!TIP]
> If something was changed directly in the device web UI, Home Assistant only shows the new value after you press
> the **"Reload settings"** button ("Konfiguration" card). Whatever you change in Home Assistant is current
> immediately.

## Reconfigure (change host/port/poll interval)

![Reconfigure](../product_pics/HA_AH_Neu-Konfiguration.png)

Via **Settings → Devices & services → ASKOHEAT+** → on the device, the **⋮**
menu → **Reconfigure**. Host/IP address, port and poll interval can be
changed at any time without setting the device up again (see also
[04_installation.md](04_installation.md)).

## Operating mode and links (Configure)

![Operating mode and links](../product_pics/HA_AH_Verbindungen.png)

Via **Settings → Devices & services → ASKOHEAT+** → on the device, the **⚙**
icon ("Configure"). Here the feed-in value and/or load setpoint can be linked
directly to any other entity (e.g. a meter/inverter sensor) — pick an entity,
confirm with OK, done. Leave empty for purely manual control. Below is the
**operating mode** (the same setting as on the dashboard). The links only work
in the *energy manager* mode. Details: [10_automation.md](10_automation.md).
