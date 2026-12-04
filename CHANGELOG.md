# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden hier festgehalten.

Format angelehnt an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
Versionierung nach [Semantic Versioning](https://semver.org/lang/de/) (die
Versionsnummer steht auch in `custom_components/askoheat_plus/manifest.json`).

Ausführlichere, erzählende Projekt-Historie (inkl. Begründungen/Entscheidungen):
[`custom_components/askoheat_plus/docs/de/07_changelog.md`](docs/de/07_changelog.md)
(Englisch: [`docs/en/07_changelog.md`](docs/en/07_changelog.md)).

## [Unreleased]

## [0.16.1] - 2026-12-04

### Behoben

- **Energiemanager: nach Neustart wurde nichts mehr an den ASKOHEAT+
  gesendet.** Der zuletzt gesetzte Wert lebte nur im Speicher; nach jedem
  Neustart oder Neuladen des Eintrags (auch beim Wechsel der Betriebsart) lief
  ohne verknüpfte Quelle kein Heartbeat mehr. Das Gerät zeigte
  `HTTP PUT JSON not connected` und schaltete nach 70 s ab.
  Jetzt wird der Wert über Neustarts gemerkt und der Heartbeat beim Start
  sofort fortgesetzt. Kennt HA noch keinen Wert, wird die Heizstufe mit dem
  aktuell am Gerät gültigen Wert (sonst 0) gesendet.

## [0.16.0] - 2026-12-04

### Behoben

- **Dashboard fehlte nach der Installation über den Marketplace.** Der
  Marketplace installiert nur `custom_components/askoheat_plus/`; das
  Dashboard musste bisher per Skript erzeugt, in `configuration.yaml`
  eingetragen und die Bilder nach `www/` kopiert werden.

### Geändert

- Die Integration stellt das Dashboard **„ASKOHEAT+“** jetzt selbst bereit
  (Seitenleiste, URL `/askoheat-plus`), mit einer Ansicht pro Gerät. Die
  Ansichten werden live aus der Entity-Registry erzeugt: Gerät hinzufügen,
  umbenennen oder löschen wirkt ohne Skript und ohne Neustart.
- Die Dashboard-Bilder liegen jetzt in der Integration (`images/`) und werden
  unter `/askoheat_plus_static/` ausgeliefert; `www/askoheat_plus/` wird
  nicht mehr gebraucht.
- Deaktivierte Entities (z. B. ein nicht angeschlossener Fühler) erscheinen
  nicht mehr als „nicht verfügbar“ im Dashboard.
- `manifest.json`: Abhängigkeiten `frontend`, `http`, `lovelace`.

### Entfernt

- `dashboard/generate_dashboard.py` und `dashboard/askoheat_plus_dashboard.yaml`.
  `dashboard/preview.py` liest die Ansichten jetzt direkt aus Home Assistant.

### Umstieg von v0.15.x

- Wer das Dashboard früher selbst eingetragen hat: den Block
  `lovelace: dashboards: askoheat-plus:` aus `configuration.yaml` entfernen
  und Home Assistant neu starten. Solange er existiert, legt die Integration
  ihr Dashboard nicht an und schreibt eine Warnung ins Log. Siehe
  [docs/de/11_dashboard.md](docs/de/11_dashboard.md#umstieg-von-v015x).

### Dokumentation

- README: Klarstellung, dass ASKOMA an dem Projekt nicht beteiligt ist und
  keinen Support leistet; neuer Abschnitt "Getestet" (Flansch-Heizstab mit
  19 Stufen voll getestet, zweites Gerät nur lesend im Monitoring).
- `14_community.md`: überarbeiteter Forumsbeitrag (Marketplace, Betriebsart,
  PUT-JSON, Smartphone-Dashboard, Hinweis zu ASKOMA, getestete Geräte).

## [0.15.2] - 2026-11-29

### Dokumentation

- Installation und Aktualisierung auf den **Marketplace** umgestellt: Seit Home
  Assistant 2026.11 ist HACS eingebaut und heißt Marketplace (*Einstellungen →
  Marketplace*, nicht in der Seitenleiste). ASKOHEAT+ steht seit der Aufnahme
  in den Standard-Katalog (2026-11-02) direkt in der Suche, ohne
  benutzerdefiniertes Repository und ohne GitHub-Anmeldung. Für Home Assistant
  2026.10 und älter bleibt der HACS-Weg als Variante A2 beschrieben.
- Neue Hinweise: Updates erscheinen unter *Einstellungen → Updates*, der
  Neustart läuft über eine Reparatur; ASKOHEAT+ lässt sich nicht unter
  *Einstellungen → Apps → Repositorys* hinzufügen (Integration, keine App).
- Der Begriff "AddOn" in Überschriften und Texten ist durch "Integration"
  ersetzt; "AddOn" steht nur noch im Namen des GitHub-Repositorys.
- README: Schnellstart für beide Wege, Badge "Standard-Katalog".
- `14_community.md`: Antrag als gemergt vermerkt, Nachtrag-Vorschlag fürs Forum.

## [0.15.1] - 2026-11-29

### Geändert

- `docs/` und `product_pics/` liegen jetzt im Repo-Root (`docs/`,
  `docs/product_pics/`) statt in `custom_components/askoheat_plus/`. HACS
  kopiert damit nur noch den eigentlichen Integrationscode in den
  Config-Ordner (rund 2,2 MB weniger pro Installation). Anregung der
  HACS-Prüfung (hacs/default#12952). README, Doku, Issue-Vorlagen und
  Dashboard-Generator verweisen auf die neuen Pfade; ältere Einträge in
  diesem Changelog nennen noch die alten.
- Dashboard auf dem Smartphone überarbeitet (mit Screenshots geprüft): die
  Betriebsart-Erklärung zeigt nur die aktive Stufe, die Gesamtübersicht
  klappt auf; Steuerverbindung als volle Kachel (Wert nicht mehr
  abgeschnitten); kürzere Titel der Verlauf-Grafen.
- Anleitung und Doku (DE/EN) überarbeitet: neue Screenshots (Dashboard,
  Smartphone, Geräteseite, Dialog "Betriebsart & Verknüpfungen"), Abschnitt
  zur Betriebsart, PUT-JSON statt Inline-Commands in Überblick und
  Architektur, README mit Betriebsart und Smartphone-Bild. Die Bilder sind
  zugeschnitten und komprimiert (`docs/product_pics/` jetzt 640 KB statt 1,9 MB).
- Der Dialog "Konfigurieren" heißt jetzt "Betriebsart & Verknüpfungen".

## [0.15.0] - 2026-11-29

### Geändert

- Dashboard als **Sections-Ansicht** (`type: sections`): stapelt sich auf dem
  Smartphone automatisch. Oben Kacheln (Temperatur, Heizleistung, Heizstufe,
  Steuerverbindung, Gerätestatus), darunter "Steuerung" mit Betriebsart,
  neuer Karte "Senden an den ASKOHEAT+" (alle Sendebefehle) und "Alle Werte
  (Details)". Die beschrifteten Bilder erscheinen nur noch auf breiten
  Bildschirmen (`MOBILE_SHOW_IMAGES`).
- `generate_dashboard.py` baut das YAML jetzt aus Datenstrukturen (PyYAML)
  statt aus Text-Templates.

### Hinzugefügt

- `dashboard/preview.py`: headless-Chromium-Screenshots (Desktop, Tablet,
  Smartphone) zur visuellen Prüfung des Dashboards.

## [0.14.0] - 2026-11-29

### Hinzugefügt

- **Betriebsart** (Auswahl auf Geräteseite, im Dashboard und im Options-Flow):
  - *Monitoring*: HA liest nur, Schreiben der Vorgaben und des Notbetriebs wird
    abgelehnt, keine Verknüpfungen, kein Keep-Alive.
  - *Manuell*: HA sendet nur selbst gesetzte Werte (≠ 0 gehalten), keine
    Verknüpfungen, kein Heartbeat bei 0.
  - *Energiemanager* (Standard): HA regelt alles, Verknüpfungen aktiv und der
    zuletzt gesetzte Wert wird auch bei `0` dauerhaft gesendet (Dauer-Heartbeat).
  Im Dashboard steht die Auswahl samt Erklärung oben in der linken Spalte.

## [0.12.0] - 2026-11-29

### Geändert

- Keep-Alive der Number-Entities alle 15 s statt 45 s, damit das Gerät
  dauerhaft `HTTP PUT JSON connected` anzeigt (die Anzeige hält nur 22 s).

### Hinzugefügt

- Dauer-Heartbeat (ab 0.14.0 Teil der Betriebsart *Energiemanager*): sendet den
  zuletzt von HA gesetzten Wert auch bei `0` weiter. Für den Betrieb mit PTH-Wizard
  "Home Assistant" am Gerät, wo HA der Energiemanager ist und dauerhaft senden
  muss (sonst Heizung aus nach 70 s, Neustart nach 140 s).

## [0.11.0] - 2026-11-29

### Geändert

- Heizstufe, Leistungsvorgabe und Einspeisewert werden jetzt per HTTP PUT mit
  JSON auf `/set` geschrieben (`SET_HEATER_STEP`, `LOAD_SETPOINT`,
  `LOAD_FEEDIN`) statt per GET-Textbefehl. Das Gerät zeigt dann
  `HTTP PUT JSON connected` statt `BROWSER CMD not connected`. Antwortet das
  Gerät mit 404/405 (Firmware ohne `/set`), fällt der Client automatisch auf
  die bisherigen GET-Befehle zurück. Keep-Alive und Notbetrieb unverändert.

### Hinzugefügt

- Sensor "Steuerverbindung" (`MODBUS.TCP_CONNECTION` aus dem regulären Poll)
  und deaktivierter Detail-Sensor mit `TCP_CONNECTION_INFO` (letzte Vorgabe).
- Dashboard: "Steuerverbindung" in der Tabelle "Alle Werte".

### Hinzugefügt

- GitHub-Issue-Formulare (`.github/ISSUE_TEMPLATE/`) für Fehlermeldungen
  und Wünsche, zweisprachig (DE/EN).

### Dokumentation

- Mermaid-Diagramme (Architektur, Datenfluss, Schreibwege, Installation,
  Update, Release u.a.) und GitHub-Alerts in Doku und README; Klarstellung,
  dass die Integration per HTTP und nicht per Modbus spricht.
- Doku (DE/EN) gegen den Code geprüft und auf den Stand v0.10.1 gebracht
  (Überblick, API-Referenz, Architektur, Entities, Installation, Entwicklung,
  Bedienung).
- README überarbeitet: Funktionsübersicht, Screenshots, HACS-Schnellstart mit
  "My Home Assistant"-Knopf, getestete Geräte, Hilfe/Fehler melden,
  Dokumentations-Tabelle und englische Kurzfassung.
- Neue Doku `docs/de/14_community.md` (+ EN): Forenbeitrag im Home Assistant
  Community Forum, HACS-Store-Antrag, veröffentlichte Texte und Vorlage für
  weitere Foren.

## [0.10.1] - 2026-10-29

### Hinzugefügt

- GitHub-Workflow `.github/workflows/validate.yml` (HACS-Action + hassfest),
  Voraussetzung für die Aufnahme in den HACS-Standard-Store. Keine
  Funktionsänderung an der Integration.

## [0.10.0] - 2026-10-29

### Hinzugefügt

- Dashboard: neue Karte "Temperatur-Funktionen" je Geräte-Ansicht (Schalter,
  Temperaturen, Zeitfenster, Fühler, Legionellenschutz, Reload-Button).
- Auswahlfelder "Einspeisewert Quelle"/"Leistungsvorgabe Quelle"
  (`select.py`): Verknüpfung mit einer Quell-Entity direkt im Dashboard
  statt nur über den Options-Flow (gleiche Einstellung, beide Wege synchron).

## [0.9.0] - 2026-10-29

### Hinzugefügt

- Temperatur-Funktionen der Geräte-Weboberfläche vollständig les- und
  schreibbar: "Aktiviert"-Schalter für Wärmepumpenanforderung/Notbetrieb,
  Minimaltemperatur, Niedertarif, Einspeisewert, Leistungsvorgabe, Heizstufe
  und Legionellenschutz (`switch.py`); Fühler-Auswahl und Legionellen-
  Intervall (neue Plattform `select.py`); neue Number-Entities
  Minimaltemperatur, Temperatur bei Einspeisewert/Leistungsvorgabe,
  Temperatur bei Heizstufe, Legionellenschutz-Zeitbegrenzung. Details:
  `docs/de/05_entities.md`.
- Button "Einstellungen neu laden" (neue Plattform `button.py`): lädt
  `getwizard.json` und die übrigen Sekundär-Endpunkte auf Anforderung neu
  (statt automatischem Polling).
- Neue Doku `docs/de/13_aktualisieren.md` (+ EN `13_updating.md`): AddOn auf
  eine neue Version aktualisieren.

### Behoben

- `api.py`: Schreiben von Installer-Einstellungen (`POST /server1/`)
  wiederholt den Request einmal, wenn das Gerät eine wiederverwendete
  Keep-Alive-Verbindung geschlossen hat ("Server disconnected").

## [0.8.0] - 2026-09-26

### Hinzugefügt

- `sensor.py`: neuer Diagnose-Sensor `device_family`, erkennt anhand von
  `HARDWARE_VERSION` ob es sich um ASKOHEAT 2.0 oder Classic, mit oder ohne
  EEPROM handelt.
- `sensor.py`: Temperatursensoren 1–4 werden jetzt automatisch aktiviert,
  sobald das Gerät für sie einen echten Wert liefert (statt `"not connected"`
  oder dem Sentinel `9999`) — auch rückwirkend für bereits eingerichtete
  Geräte, ohne dass man sie manuell in den Entity-Einstellungen freischalten
  muss.

- Dashboard, Bild 1: Zeile "Zuletzt aktualisiert: vor …" (Herzschlag/
  Zeitstempel des letzten erfolgreichen Polls).
- Neuer Options-Flow ("⋮ → Konfigurieren"): Einspeisewert und
  Leistungsvorgabe lassen sich jetzt direkt mit einer beliebigen Entity
  verknüpfen (z.B. einem Zähler-/Wechselrichter-Sensor), ohne Automation.
  Nutzt intern denselben `number.set_value`-Service wie die manuelle
  Bedienung, der bestehende Keep-Alive greift also automatisch. Die
  bisherige Blueprint bleibt als Alternative für Nutzer mit eigenen
  Bedingungen/Filtern bestehen.
- `sensor.py`: Diagnose-Sensor `communication_timeout_heater_off`/`_reset`
  aus `getwizard.json` (bewusst read-only auf Andreas' Wunsch).
- Neue `number`-Entities (`number.py`) und neue `time`-Plattform (`time.py`):
  Legionellenschutz-Zieltemperatur/-Startzeit, Niedertarif-Zeitfenster +
  Zieltemperatur, Einspeise-Zeitfenster, Wärmepumpen-Anforderung Ein-/
  Aus-Stufe + Zieltemperatur, Auto-Abschaltung-Timeout, Auto-Reboot-Zeit —
  schreibbar über den neu verifizierten `POST /server1/`-Endpunkt
  (`api.py`: `async_write_wizard`). Live gegen das Testgerät verifiziert:
  reines Merge, kein 60s-Verfall, kein Keep-Alive nötig. Details:
  `docs/de/07_changelog.md`.
- Dashboard: zwei `history-graph`-Karten pro Geräte-Ansicht
  (Temperaturverlauf Sensor 0–4, Heizleistungsverlauf), Standard 24h.
- Dashboard: Geräte-IP-Adresse als zusätzliche Zeile in der Markdown-Karte.
- Dashboard: explizites 3-Spalten-Layout (Fallback-Tabelle links,
  Heizstab-/Zählerschrank-Bild übereinander in der Mitte, Verlaufs-Grafen
  rechts) über `horizontal-stack`/`vertical-stack` statt Standard-Masonry,
  Geräte-Ansicht auf `type: panel` gesetzt (volle Breite statt einer
  einzelnen, winzigen Masonry-Spalte).

### Geändert

- Dashboard, Bild 1 (Heizstab-Nahaufnahme): Wertfelder verschoben, damit das
  eigentliche ASKOHEAT+-Heizelement (nicht die größere Wärmetauscher-Wendel)
  sichtbar bleibt — T0/Heizleistung ganz links, T1–T4 weiter rechts.
- Dashboard, Bild 2 (Zählerschrank): "Stufe"-Label auf die freie Wandfläche
  neben dem Tank verschoben, aus demselben Grund.
- Dashboard, Bild 1: Beschreibungstext über der Karte entfernt (nicht mehr
  für nötig befunden).
- Dashboard, Bild 1: Feinlayout nach Andreas' Skizze — T0 direkt rechts neben
  dem Heizelement, T1–T4 rechtsbündig mit T0 ausgerichtet, Heizleistung
  mittig unter dem Heizelement.
- Dashboard, Bild 2: "Stufe"-Label zeigt jetzt die tatsächliche (Ist-)
  Heizstufe statt der Ziel-Heizstufe, damit es auch bei aktivem Notbetrieb
  korrekt mitläuft.
- Herzschlag-Zeitstempel nutzt jetzt eine eigene `last_update`-Diagnose-
  Entity statt `last_updated` eines gewöhnlichen Sensors (der nur bei
  Wertänderung aktualisiert wird), damit er wirklich jeden Poll widerspiegelt.
- Code-Kommentare und Docstrings im gesamten Python-Code durchgängig auf
  Deutsch.

### Dokumentation

- Die durchnummerierte Projekt-Doku liegt jetzt unter `docs/de/` (weiterhin
  primär/maßgeblich) mit einer vollständigen englischen Übersetzung
  parallel unter `docs/en/`.
- Neue Doku `12_bedienung.md`/`12_usage.md`: Bedienungsanleitung mit
  Screenshots (Dashboard, Geräteseite, Neu-Konfigurieren, Verknüpfungen).
- `product_pics/`: 4 HA-Screenshots + 5 Produktbilder ergänzt;
  `RC_Einschrauber.png` zur Wiedererkennung ins README eingebunden.

## [0.7.0] - 2026-09-25

### Hinzugefügt

- `dashboard/generate_dashboard.py`: erzeugt das Dashboard automatisch aus
  der aktuellen Geräte-Registry — eine Ansicht pro eingerichtetem
  ASKOHEAT+-Gerät, unterstützt beliebig viele Geräte.

### Geändert

- `api.py`: robustere Fehlerbehandlung (`RuntimeError` bei geschlossener
  Session während Neustart wird jetzt sauber als `AskoheatApiError`
  behandelt statt ungefangen durchzuschlagen).

### Bekannt

- Home Assistant entfernt Geräte/Entities beim Löschen eines Config-Entry
  bereits automatisch (Kernverhalten) — keine Änderung an dieser Integration
  nötig. Recorder-Verlaufsdaten bleiben bewusst erhalten.

## [0.6.0] - 2026-09-25

### Hinzugefügt

- ASKOMA-Markenbilder (`custom_components/askoheat_plus/brand/`): `icon.png`,
  `icon@2x.png`, `logo.png`, `dark_logo.png`, `dark_logo@2x.png`.
- Nachträgliche Rekonfiguration: Host/Port/Abfrageintervall über "Geräte &
  Dienste → ASKOHEAT+ → Neu konfigurieren" jederzeit änderbar, nicht mehr nur
  beim Ersteinrichten.

### Geändert

- `docs/04_installation.md`: Schritt-für-Schritt-Anleitung zur Installation
  eines Terminal-Add-ons ergänzt (vorher nur erwähnt, nicht erklärt) sowie
  Hinweis zur nachträglichen Rekonfiguration.
- Dashboard-Label-Abstände korrigiert (Feedback nach Screenshot-Review).

## [0.5.0] - 2026-09-25

### Hinzugefügt

- Phase 3 (Dashboard): eigenes YAML-Mode-Lovelace-Dashboard "ASKOHEAT+" mit
  zwei Bild-Karten (Temperatursensoren 0–4 + Heizleistung am Tank;
  Ziel-Heizstufe/Leistungsvorgabe/Einspeisewert am Zählerschrank), auf Basis
  der vom Nutzer bereitgestellten Askoma-Renderbilder.
- `temperature_sensor_1`..`4`-Sensoren (bisher nur Sensor 0).

### Bekannt

- Dashboard-Bilder müssen manuell nach `www/askoheat_plus/` kopiert werden
  (kein Symlink möglich, siehe `docs/11_dashboard.md`).
- Label-Positionen sind ein Startpunkt, nicht final feinjustiert.

## [0.4.0] - 2026-09-25

### Hinzugefügt

- Neue `switch.emergency_mode`-Entity: steuert den Notbetrieb über die
  parameterlosen `on`/`off`-Endpunkte (physische Taste am Gerät, kein
  60s-Verfall). Live bestätigt gegen das Testgerät.

### Entfernt

- Der read-only Binary-Sensor `emergency_mode` — ersetzt durch die neue
  Switch-Entity (Anzeige + Steuerung in einem).
- Verwaiste Entity-Registry-Einträge aus vorherigen Aufräumarbeiten manuell
  entfernt (Backup der Registry vorher angelegt).

## [0.3.0] - 2026-09-25

### Hinzugefügt

- **Keep-Alive für Number-Entities:** gesetzte Werte werden alle 45s
  automatisch erneut gesendet, solange sie `≠ 0` sind — verhindert den
  geräteseitigen 60s-Auto-Verfall, ohne dass man selbst nachsetzen muss.
  Korrigiert die ursprüngliche 0.2.0-Design-Entscheidung nach Rückmeldung von
  Andreas (Hersteller erwartet ein kontinuierlich steuerndes Gerät).
- Automation-Blueprint `blueprints/askoheat_plus_feedin_from_meter.yaml`, um
  den Einspeisewert automatisch aus einem Zähler-/Wechselrichter-Sensor zu
  befüllen. Anleitung: `docs/10_automatisierung.md`.
- GitHub-Spiegel (`github.com/Andreas8476/AH-HomeAssistent-AddOn`) für die
  HACS-Installation (HACS unterstützt nur GitHub). Ab jetzt wird jeder Commit
  auf beide Remotes gepusht.
- Vollständige HACS-Installationsanleitung inkl. HACS-Ersteinrichtung.
- Attribution: Andreas Stegemann + Claude (Sonnet 5) als Autoren, Hinweis auf
  ASKOMA-AG-Zugehörigkeit (privates Projekt).

## [0.2.0] - 2026-09-25

### Hinzugefügt

- Phase 2 (Steuern): drei `number`-Entities — Ziel-Heizstufe, Leistungsvorgabe,
  Einspeisewert. Schreiben über die dokumentierten Inline-Command-Endpunkte
  (`heater%20step`, `load%20setpoint`, `load%20feedin`), Wertebereiche
  dynamisch vom Gerät (Anzahl Heizstufen/max. Leistung) bzw. int16-Bereich für
  den Einspeisewert.
- Referenzdoku [`09_modbus-status-flags.md`](docs/de/09_modbus-status-flags.md):
  Bit-für-Bit-Bedeutung der Modbus-Status-/Fehler-Register, aus der
  offiziellen Registerdoku des Herstellers.

### Entfernt

- Die read-only Diagnose-Sensoren `set_heater_step`/`set_load_feedin` aus
  Phase 1 — ersetzt durch die neuen, gleichnamigen Number-Entities (Anzeige
  + Steuerung in einem).

### Verifiziert

- Phase 1 erfolgreich gegen echtes Testgerät (`192.168.20.54`) geprüft — alle
  Entities liefern plausible Werte.

### Bekannt

- Vom Gerät gesetzte Werte verfallen nach ~60s ohne erneutes Senden
  (Herstellerverhalten) — kein automatischer Keep-Alive implementiert, siehe
  `docs/02_api-referenz.md`.

## [0.1.0] - 2026-09-25

### Hinzugefügt

- Phase 1 (Lesen): Custom Integration mit Config Flow, `DataUpdateCoordinator`
  (pollt `gethome.json`), 13 Sensoren, 5 Binary-Sensoren.
- Vier Sekundär-Endpunkte (`getwizard_status.json`, `gettemperature_calibration.json`,
  `getreg.json`, `getwizard.json` reserviert) werden einmalig beim Start geladen.
- Durchnummerierte Projekt-Doku (`01`–`08`) inkl. Neuerstellungs-Prompt.

### Noch nicht enthalten

- Phase 2: Steuerung/Schreiben (Heizstufe, Leistungsvorgabe, Einspeisewert).
- Phase 3: Lovelace-Dashboard mit Heizstab-Bildern.

[Unreleased]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.10.1...main
[0.10.1]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.10.0...v0.10.1
[0.10.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.9.0...v0.10.0
[0.9.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.8.0...v0.9.0
[0.8.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.7.0...v0.8.0
[0.7.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.6.0...v0.7.0
[0.6.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.5.0...v0.6.0
[0.5.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.4.0...v0.5.0
[0.4.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.3.0...v0.4.0
[0.3.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.2.0...v0.3.0
[0.2.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/compare/v0.1.0...v0.2.0
[0.1.0]: https://gitlab.com/SyberAlf/ah-homeassistent-addon/-/tags/v0.1.0
