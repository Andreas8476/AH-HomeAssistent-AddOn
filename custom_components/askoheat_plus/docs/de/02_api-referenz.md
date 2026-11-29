# 02 — API-Referenz

*[English version](../en/02_api-reference.md)*

Quelle: Herstellerdoku "ASKOHEAT+ JSON" und "Askoheat+ Steuerung via REST API"
(Askoma Confluence-Export, dem Projekt als Anhang übergeben) sowie ein realer
Beispiel-Dump aller Endpunkte eines Andreas' eigenen Geräts
(`b4:8a:0a:49:5b:9c`, IP `.53` im Dump; Testgerät für diese Integration ist
`192.168.20.54`).

Für die Bedeutung der einzelnen Bits in den Status-/Fehler-Feldern
(`MODBUS_VAL_STATUS`, `MODBUS_VAL_STATUS_EXTENDED`, `MODBUS_VAL_ERROR_STATUS`,
...) siehe die eigene Referenz [09_modbus-status-flags.md](09_modbus-status-flags.md)
(Quelle: offizielle Modbus-Registerdoku).

Grundsätzliches: alle Endpunkte sind einfache, **unauthentifizierte** `GET`-
Requests auf `http://<host>/<endpunkt>`, Antwort ist JSON. Es gibt Dutzende
Endpunkte (`getall.json`, `_values.json`, `getcon.json`, `getsenec.json`, ...) —
diese Integration nutzt bewusst nur eine Teilmenge, siehe unten.

## Abfrage-Strategie (ESP32 schonen)

> [!IMPORTANT]
> Der ASKOHEAT+ läuft auf einem ESP32. Die geräteeigene Weboberfläche fragt ihre
> eigene "home"-Seite laut Herstellerdoku alle 2 Sekunden ab — das ist also die
> Referenz für "unbedenklich". Diese Integration ist bewusst deutlich
> zurückhaltender:

| Endpunkt | Verwendung | Intervall |
|---|---|---|
| `gethome.json` | Haupt-Polling: Gerätestammdaten + Live-Werte + Soll-Werte + Status/Relais in einer Antwort | Coordinator-Intervall, Default **30s**, einstellbar 10–300s |
| `getwizard_status.json` | Verbindungsdiagnose (TCP/RTU/SENEC/SMA) | beim Start und per Button „Einstellungen neu laden“ |
| `gettemperature_calibration.json` | präzise Temperaturwerte (2 Nachkommastellen) + Kalibrier-Offsets | beim Start und per Button „Einstellungen neu laden“ |
| `getreg.json` | Installationsdaten (`EXTRA.*`: PV-Peak, Batteriegröße, Pufferspeicher) | beim Start und per Button „Einstellungen neu laden“ |
| `getwizard.json` | voller Konfigurations-Dump (groß) — Referenz/Diagnose | beim Start und per Button „Einstellungen neu laden“ |

**Sekundär-Endpunkte:** werden bewusst nicht regelmäßig abgefragt, sondern beim
Start der Integration und auf Anforderung über den Button „Einstellungen neu
laden“ (`button.py`, `coordinator.async_reload_secondary`). Ein automatisches
Intervall wurde verworfen, um den ESP32 nicht zusätzlich zu belasten; nach
einem Schreibzugriff über Home Assistant ist der lokale Stand ohnehin sofort
aktuell — siehe [07_changelog.md](07_changelog.md).

```mermaid
flowchart LR
    subgraph REG["Regelmäßig"]
        T["Coordinator-Intervall<br/>Standard 30 s, einstellbar 10 bis 300 s"] --> G["gethome.json"]
    end
    subgraph SEL["Selten"]
        S["Start der Integration"] --> SEC["getwizard.json, getwizard_status.json,<br/>gettemperature_calibration.json, getreg.json"]
        B["Button Einstellungen neu laden"] --> SEC
    end
```

## Warum ausgerechnet diese 5 Endpunkte

Auf Wunsch von Andreas eingegrenzt, weil `gethome.json` (die Datenquelle der
Geräte-eigenen "Home"-Seite) bereits fast alles enthält, was man für einen
Überblick braucht — und die vier übrigen gezielt Zusatzinfos liefern, die
`gethome.json` nicht hat (Kalibrierung, Verbindungsdiagnose, Installations-
Metadaten, vollständige Rohkonfiguration).

## `gethome.json` — Struktur (Auszug, relevante Felder)

```
TYPE
ASKOHEAT_PLUS_INFO.
    DEVICEID                  # MAC-artige ID, genutzt als unique_id
    ARTICLE_NAME / ARTICLE_NUMBER / SERIAL_NUMBER
    HARDWARE_VERSION / SOFTWARE_VERSION
    HEATER_1_POWER..HEATER_6_POWER, NUMBER_OF_STEPS, NUMBER_OF_HEATER, MAX_POWER
    ERROR_STATUS               # "fine" oder Fehlertext
    LEGIO_INFO                 # "disabled" oder Statustext
ACTUAL_VALUES.
    ACTUAL_HEATER_STEP         # aktuelle Heizstufe (Zahl)
    ACTUAL_HEATER_LOAD         # aktuelle Leistung in Watt (reine Zahl)
    ACTUAL_HEATER_LOAD_WATTS   # dieselbe Info als Text ("0 watts")
    ACTUAL_TEMPERATURE_LIMIT   # Text, z.B. "none (current 25 °C)"
    TEMP_SENSOR_0..4           # Text mit Einheit, z.B. "25 °C" / "not connected"
    PUMP_OUTPUT                # "active" / "not active"
SET_INPUTS.
    SET_HEATER_STEP, SET_LOAD_SETPOINT, SET_LOAD_FEEDIN   # Sollwerte (Phase 2 relevant)
STATUS_FLAGS.
    ERROR, EMERGENCY_MODE, HEATER_DISABLED, RELAYBOARD_CONNECTED, CURRENT_FLOW, ...
    HEATER_1_RELAY..HEATER_6_RELAY   # Freitext "off (1x on today) (saldo +135393 used 0)"
```

Felder wie `"0 watts"`, `"25 °C"` sind **Text mit angehängter Einheit** — die
Integration liest sie über einen generischen Zahlen-Extraktor
(`api.extract_number`, Regex `-?\d+(?:[.,]\d+)?`), nicht über String-Split.

## Setzen von Werten (Inline-Commands, seit Phase 2 implementiert)

Ab Firmware 4.6.2 lassen sich Werte per GET auf eine URL-kodierte JSON-Struktur
setzen, z.B. `curl 'http://askoheat.local/%7B%22MODBUS_CMD_SET_HEATER_STEP%22:%223%22%7D'`
(entspricht `{"MODBUS_CMD_SET_HEATER_STEP":"3"}`). Diese Integration nutzt
stattdessen die sprechenderen, in der Herstellerdoku ("Askoheat+ Steuerung via
REST API", Abschnitt "Hilfsmittel zur Installation") empfohlenen
Pfad-Endpunkte mit Query-Parameter — weniger fragil als URL-kodiertes JSON im
Pfad:

| Number-Entity | Endpunkt | Entspricht |
|---|---|---|
| Ziel-Heizstufe | `heater%20step?value=x` | `MODBUS_CMD_SET_HEATER_STEP` |
| Leistungsvorgabe | `load%20setpoint?value=nnn` | `MODBUS_CMD_LOAD_SETPOINT_VALUE` |
| Einspeisewert | `load%20feedin?value=nnn` | `MODBUS_CMD_LOAD_FEEDIN_VALUE` |

Implementiert in `api.py` (`AskoheatApiClient.async_send_command`) und
`number.py` (`AskoheatNumber.async_set_native_value`).

### Bevorzugter Weg seit v0.11.0: HTTP PUT mit JSON

Die drei Werte werden bevorzugt per `PUT http://<IP>/set` mit
`Content-Type: application/json` geschrieben (`AskoheatApiClient.async_set_input`
→ `async_put_json`). Grund: Das Gerät zählt einen JSON-Heizbefehl als
Verbindung (`MODBUS.TCP_CONNECTION` = `HTTP PUT JSON connected`), ein
Textbefehl per GET dagegen nur als `BROWSER CMD not connected`.

| Number-Entity | JSON-Feld | GET-Rückfall |
|---|---|---|
| Ziel-Heizstufe | `SET_HEATER_STEP` | `heater%20step?value=x` |
| Leistungsvorgabe | `LOAD_SETPOINT` | `load%20setpoint?value=nnn` |
| Einspeisewert | `LOAD_FEEDIN` | `load%20feedin?value=nnn` |

- Body z.B. `{"SET_HEATER_STEP": "5", "VERBOSE": "off"}`, Werte als Text.
  `VERBOSE: off` verkürzt die Antwort auf `OK` (ältere Firmware, z.B. ANE,
  ignoriert das und liefert `getcmd.json`; beides ist HTTP 200 und wird verworfen).
- **Rückfall:** Antwortet das Gerät auf `PUT /set` mit 404 oder 405 (Firmware
  ohne `/set`), schaltet der Client für die Sitzung auf die GET-Befehle um
  (`put_supported` = `False`). Andere Fehler (z.B. 503 "UPDATE IN PROGRESS")
  lösen **keinen** Rückfall aus, sondern einen Fehler in der UI.
- Der Keep-Alive läuft auch bei PUT (Vorgaben verfallen weiter), seit v0.12.0 alle 15 s statt 45 s, siehe unten.
- Live geprüft am 2026-11-29 gegen 5.3.ek und ANE.acn: beide antworten mit
  200 und zeigen danach `HTTP PUT JSON connected`. Notbetrieb (`on`/`off`) hat
  keine PUT-Entsprechung und bleibt GET.

Zusätzlich gibt es **parameterlose** Befehle, die exakt der physischen Taste
am Gerät entsprechen — kein `?value=`, kein 60s-Verfall (das Gerät behält den
Zustand bis zur nächsten Betätigung, wie eine echte Taste):

| Switch-Entity | Endpunkt (an) | Endpunkt (aus) |
|---|---|---|
| Notbetrieb | `on` | `off` |

Implementiert in `api.py` (`AskoheatApiClient.async_send_bare_command`) und
`switch.py` (`AskoheatSwitch`).

> [!IMPORTANT]
> **automatischer Verfall nach 60 Sekunden, per Keep-Alive verhindert:**
> Laut Herstellerdoku löscht der Askoheat+ einen so gesetzten Wert nach 60
> Sekunden automatisch, wenn er nicht von einem (anderen) Steuergerät erneut
> gesendet wird — das Gerät **erwartet ausdrücklich** ein kontinuierlich
> steuerndes Gerät. Anders als beim Lese-Polling (siehe "Abfrage-Strategie"
> oben) ist regelmäßiges erneutes Senden hier laut Hersteller vorgesehenes
> Verhalten, kein Zusatzrisiko für den ESP32.

Jede Number-Entity (`number.py`) merkt sich daher den zuletzt gesendeten Wert
und sendet ihn per `async_track_time_interval` alle
`NUMBER_KEEPALIVE_INTERVAL` (Default **15 Sekunden**, sicher unter dem
60s-Fenster) automatisch erneut — solange der Wert `≠ 0` ist. Wird der Wert
auf `0` gesetzt (oder die Entity entfernt/Integration entladen), stoppt der
Keep-Alive sofort. Ein per Home Assistant gesetzter Wert bleibt damit aktiv,
bis er explizit geändert wird — keine manuelle Wiederholung/Automation für
den reinen Erhalt nötig. Für die automatische **Herkunft** des
Einspeisewerts (z.B. aus einem Zähler/Wechselrichter) siehe
[10_automatisierung.md](10_automatisierung.md).

### Betriebsart: Monitoring, Manuell, Energiemanager (seit v0.14.0)

Das Gerät zeigt `HTTP PUT JSON connected` nur, wenn in den letzten **22 s** ein
JSON-Heizbefehl kam; der Keep-Alive sendet deshalb alle **15 s** (vorher 45 s).
Ist am Gerät der PTH-Wizard **"Home Assistant"** (Typ 1039) gewählt, ist HA
dessen Energiemanager und muss dauerhaft senden: Ohne Vorgabe schaltet das Gerät
nach `COMMUNICATION_TIMEOUT_HEATER_OFF` (Standard 70 s) die Heizung aus und
startet nach `COMMUNICATION_TIMEOUT_RESET` (Standard 140 s) neu. Der Wert `0`
ist beim Einspeisewert gültig ("Netz ausgeglichen") und muss deshalb ebenfalls
weitergesendet werden.

Wie weit HA steuert, legt die **Betriebsart** fest (Auswahl "Betriebsart" auf
der Geräteseite und oben im Dashboard, oder Options-Flow). Standard:
Energiemanager.

| Betriebsart | Schlüssel | Verhalten |
|---|---|---|
| Monitoring | `monitoring` | HA liest nur. Schreiben von Heizstufe, Leistungsvorgabe, Einspeisewert und Notbetrieb wird mit einer Fehlermeldung abgelehnt, kein Keep-Alive, Verknüpfungen ruhen. Ein anderer Regler (Modbus) steuert ungestört. |
| Manuell | `manual` | HA sendet nur, was der Nutzer selbst setzt. Werte ungleich 0 werden per Keep-Alive gehalten (sonst Verfall nach 60 s), `0` wird nicht weitergesendet. Verknüpfungen ruhen, nichts ändert sich automatisch. |
| Energiemanager | `energy_manager` | HA regelt alles: Verknüpfungen aktiv, der zuletzt gesetzte Wert wird alle 15 s auch bei `0` weitergesendet (Dauer-Heartbeat). |

- Gesendet wird in allen Betriebsarten erst, nachdem HA selbst einen Wert gesetzt
  hat bzw. die Verknüpfung beim Start synchronisiert hat.
- Beim Wechsel lädt die Integration neu (Optionen des Config-Entry, wie bei der
  Quellen-Auswahl). Zuvor gesendete Werte verfallen am Gerät nach höchstens 60 s.
- Die gewählten Quellen der Verknüpfungen bleiben gespeichert und wirken wieder
  im Modus Energiemanager.
- Installer-Einstellungen (Temperatur-Funktionen, Zeitfenster, `POST /server1/`)
  sind keine Steuerung und bleiben in allen Betriebsarten änderbar.
- Umsetzung: `const.py` (`get_control_mode`), `number.py`
  (`_keepalive_wanted`, Sperre im Monitoring), `switch.py` (Notbetrieb),
  `link.py`, `select.py` (`AskoheatControlModeSelect`).


Wertebereiche der Number-Entities: Ziel-Heizstufe `0`–`NUMBER_OF_STEPS`
(dynamisch vom Gerät, Fallback 19), Leistungsvorgabe `0`–`MAX_POWER`
(dynamisch, Fallback 20000 W), Einspeisewert `-32768`–`32767` (int16-Bereich,
negativ = Einspeisung/Überschuss, positiv = Bezug).

## Installer-Einstellungen schreiben (`POST /server1/`, seit Phase 4)

Andere Einstellungen als die drei Inline-Commands oben (Legionellenschutz,
Niedertarif, Einspeise-Zeitfenster, Wärmepumpen-Anforderung, Auto-Abschaltung,
Auto-Reboot — dieselben Felder, die auch `getwizard.json` liefert und die
Geräte-eigene Weboberfläche unter `extended.html` anzeigt) werden **nicht**
über die Inline-Command-Endpunkte gesetzt, sondern über einen eigenen
POST-Endpunkt.

Gefunden durch Analyse der Geräte-eigenen JavaScript-Dateien
(`Jbootloader.js`: `xBASEURL="/server1/"`; `Jxfunc.js`:
`sendBatchChanges`/`sendPayloadOnce`/`sendDataOnly`) und **live gegen das
Testgerät verifiziert** (mit Andreas' ausdrücklicher Freigabe, da `.54` sein
Testgerät ist):

```
POST http://<host>/server1/
Content-Type: application/json
Body: {"<WIZARD_SCHLÜSSEL>": "<WERT>"}
```

Bestätigtes Verhalten:

- **Reines Merge, kein Ersetzen:** nur die im Body übergebenen Schlüssel
  ändern sich, alle übrigen Werte in `getwizard.json` bleiben unverändert.
  Verifiziert per Vollständigem Vorher/Nachher-Diff aller Felder nach einem
  No-Op-Schreiben (`AUTO_REBOOT_HOUR` unverändert zurückgeschrieben) — einzige
  Abweichung war der ohnehin tickende `SOFTWARE_UPDATE`-Countdown-Text.
- **Kein 60s-Verfall:** anders als die Inline-Commands (siehe oben) bleiben
  so gesetzte Werte dauerhaft bestehen. Verifiziert durch Setzen, 65s Warten,
  erneutes Abfragen — Wert war noch da. Kein Keep-Alive für diese Entities
  nötig.
- Die Antwort ist der vollständige, aktualisierte `getwizard.json`-Dump
  (nicht nur ein Echo der gesendeten Felder) — `AskoheatWizardNumber`/
  `AskoheatWizardTime` nutzen das, um `coordinator.secondary.wizard` sofort
  zu aktualisieren, ohne auf den nächsten Poll warten zu müssen.
- Werte werden als JSON-**Strings** übergeben (auch reine Zahlen, z.B.
  `"3"` nicht `3`) — entspricht dem Format, in dem das Gerät sie auch selbst
  in `getwizard.json` zurückliefert.

Implementiert in `api.py` (`AskoheatApiClient.async_write_wizard`),
`number.py` (`AskoheatWizardNumber`) und `time.py` (`AskoheatWizardTime`).
Entity-Liste: [05_entities.md](05_entities.md). Kommunikations-Timeout bleibt
bewusst read-only, siehe dort.

Andreas' Hinweis: nicht für alle Werte existiert dieser sprechende REST-Pfad
— manche werden stattdessen über
`curl 'http://<host>/{"<VARIABLE>":"<WERT>"}'` (JSON direkt im URL-Pfad, kein
`/server1/`-Präfix) gesetzt. Für alle in dieser Integration bisher
abgebildeten Installer-Einstellungen hat sich `POST /server1/` jedoch als
funktionierender, einheitlicher Weg bestätigt.

## Datenschutz-Hinweis zu `getreg.json`

`getreg.json` enthält neben `EXTRA.*` (Installationsdaten) auch `USER_CONTACT.*`
und `INSTALLER_CONTACT.*` mit echten Namen, Telefonnummer und E-Mail-Adresse.
Diese Integration liest diesen Endpunkt zwar ab, bildet aber **bewusst nur
`EXTRA.*`** als Entities ab — die Kontaktfelder landen nicht in der
Recorder-Historie.
