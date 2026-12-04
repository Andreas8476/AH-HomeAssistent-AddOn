# 11 — Dashboard (Phase 3)

*[English version](../en/11_dashboard.md)*

## Was es ist

Ein eigenes Lovelace-Dashboard "ASKOHEAT+", das die Integration selbst
bereitstellt (seit v0.16.0, siehe unten) — **eine eigene Ansicht
(View/Tab) pro eingerichtetem ASKOHEAT+-Gerät**, mit zwei `picture-elements`-
Karten je Ansicht, die Andreas' eigene Askoma-Renderbilder als Hintergrund
zeigen und Live-Werte als Overlay-Labels direkt auf dem Bild positionieren:

- **Karte 1** (`custom_components/askoheat_plus/images/boiler-sensors.png`): Temperatursensoren
  0–4 (Sensor 0 = immer am Heizstab) sowie die aktuelle Heizleistung, plus
  eine Zeile mit dem Zeitpunkt der letzten Aktualisierung ("Herzschlag") und
  der Geräte-IP-Adresse.
- **Karte 2** (`custom_components/askoheat_plus/images/boiler-meter.png`): Ziel-Heizstufe am Tank,
  Leistungsvorgabe und Einspeisewert am Zählerschrank im Bild.
- Zwei **Verlaufs-Grafen** (`history-graph`): Temperaturverlauf (Sensor 0–4)
  und Heizleistungsverlauf, beide standardmäßig mit `hours_to_show: 24`.
- Zusätzliche **Fallback-Tabellenkarte** mit denselben Werten als normale
  Liste (falls die Bild-Overlays mal nicht laden oder man es lieber tabellarisch mag).

**Layout (ab v0.15.0, Sections-Ansicht):** Jede Geräte-Ansicht ist eine
`type: sections`-Ansicht mit höchstens drei Spalten. Auf dem Smartphone
stapeln sich die Abschnitte automatisch untereinander, auf dem Desktop stehen
sie nebeneinander:

| Abschnitt | Inhalt |
|---|---|
| 1 Status & Steuerung | Kopfzeile (Zuletzt aktualisiert, IP), **Kacheln** (Temperatur, Heizleistung, Heizstufe, Steuerverbindung, Gerätestatus), dann "Steuerung": **Betriebsart** mit Erklärung, **Senden an den ASKOHEAT+** (Ziel-Heizstufe, Leistungsvorgabe, Einspeisewert, Quellen, Notbetrieb) und **Alle Werte (Details)** |
| 2 Verlauf & Funktionen | Temperaturverlauf, Heizleistungsverlauf, Temperatur-Funktionen |
| 3 Bilder | Heizstab- und Zählerschrank-Bild mit Beschriftungen |

> [!NOTE]
> **Smartphone:** Die beschrifteten Bilder (Abschnitt 3) sind auf schmalen
> Bildschirmen kaum lesbar (Labels überlappen, Schrift zu klein). Sie werden
> unter 600 px Breite per `visibility`-Bedingung ausgeblendet; die Kacheln
> oben zeigen dieselben Werte. In `dashboard_views.py` lässt sich das mit
> `MOBILE_SHOW_IMAGES = True` ändern (Bilder dann ganz unten).

**Vorschau-Screenshots:** `dashboard/preview.py` startet einen headless
Chromium, meldet sich mit einem langlebigen Zugangstoken an und speichert je
Ansicht Screenshots für Desktop (1440 px), Tablet (820 px) und Smartphone
(390 px). Das Token legt der Nutzer selbst an (Profil → Sicherheit) und
übergibt es per `HA_TOKEN` oder `--token-file`; es wird nicht im Repo
gespeichert. Voraussetzungen auf dem Alpine-Host: `apk add chromium nodejs
font-noto-emoji`, `pip install playwright` und `PLAYWRIGHT_NODEJS_PATH=$(which node)`.

**Label-Positionen (Bild 1):** Der Tank enthält zwei optisch unterscheidbare
Teile: die große Heizwendel (Wärmetauscher-Spirale) und das eigentliche
ASKOHEAT+-Heizelement (die kleinere orangene Wendel darunter/dahinter, direkt
neben dem weißen Sensor-Puck). Aktuelles Layout (nach Andreas' Skizze):
T0 sitzt rechts direkt neben dem ASKOHEAT+-Heizelement; T1–T4 sind sauber
rechtsbündig mit T0 ausgerichtet (dieselbe `left`-Spalte); die Heizleistung
sitzt mittig unter dem Heizelement. Auf Bild 2 wurde "Stufe" vom Tank weg
auf die freie Wand-/Bodenfläche verschoben, damit das Heizelement dort
ebenfalls sichtbar bleibt.

**Herzschlag/Zeitstempel:** Die Markdown-Karte über Bild 1 zeigt
`Zuletzt aktualisiert: vor …` als Jinja-Template, ausgelesen aus der eigenen
`last_update`-Diagnose-Entity (siehe `coordinator.py`/`sensor.py`) statt aus
`last_updated` eines gewöhnlichen Sensors — letzteres ändert sich nur bei
echter Wertänderung, nicht bei jedem Poll. Direkt darunter: die Geräte-IP
(`📡 Gerät: ...`), gelesen aus dem `host`-Feld des jeweiligen Config-Entry
(`.storage/core.config_entries`), nicht aus einer Entity.

**Verlaufs-Grafen:** Andreas' Wunsch war ein schneller Blick auf den
Temperatur-/Leistungsverlauf, ohne extra in die Entity-Historie zu wechseln.
`history-graph` ist die passende Standard-Lovelace-Karte dafür — braucht
keine eigene Recorder-Konfiguration, da Home Assistant Sensor-Historie
ohnehin standardmäßig aufzeichnet. `hours_to_show: 24` ist der von Andreas
gewünschte Standard-Zeitraum (änderbar über `HISTORY_TEMPERATURE_KEYS`/
`HISTORY_LOAD_KEY` bzw. den `hours_to_show`-Wert in `dashboard_views.py`).

> [!NOTE]
> **Zu den Bildern:** Es sind Andreas' eigene, unveränderte
> Original-Renderbilder von Askoma — ich habe keine Möglichkeit, neue Bilder zu
> erzeugen. Die Positionierung der Overlay-Labels (Prozent-Koordinaten) ist ein
> sinnvoller Startpunkt, keine Präzisionsmessung realer Sensorpositionen. Für
> mehrere Geräte wird aktuell für jede Ansicht **dasselbe** Bildpaar verwendet
> (kein Foto pro Gerätemodell verfügbar) — inhaltlich aber korrekt getrennt,
> da jede Ansicht auf die Entities des jeweiligen Geräts zeigt.

## Temperatur-Funktionen und Quellen-Auswahl

Die linke Spalte jeder Geräte-Ansicht enthält unter "Alle Werte" eine
zweite Karte **"Temperatur-Funktionen"**, aufgebaut wie die gleichnamige
Kachel der Geräte-Weboberfläche: pro Funktion ein Abschnitt mit
"Aktiviert"-Schalter, Temperatur und ggf. Von/Bis-Zeitfenster, dazu Fühler,
Legionellenschutz (Intervall, Startzeit, Zeitbegrenzung) und der Button
"Einstellungen vom Gerät neu laden". Alles direkt bedienbar. Details zu den
Entities: [05_entities.md](05_entities.md). Gerätebedingt gemeinsam:
Temperatur bei Einspeisewert/Leistungsvorgabe (ein Wert) und der Fühler (ein
Wert für alle Funktionen außer Legionellenschutz) — erscheint deshalb in
beiden Zeilen bzw. nur einmal.

In "Alle Werte" gibt es außerdem je ein Auswahlfeld **"↳ … Quelle"** unter
Leistungsvorgabe und Einspeisewert, um dort direkt eine Entity zu
verknüpfen, siehe [10_automatisierung.md](10_automatisierung.md).

## Mehrere Heizstäbe: automatisch, ohne Skript (seit v0.16.0)

So entsteht das Dashboard:

```mermaid
flowchart LR
    CE["Eingerichtete ASKOHEAT+-Geräte<br/>(Config-Entries)"] --> DV
    ER["Entity-Registry<br/>aktuelle Entity-IDs"] --> DV
    DV["dashboard_views.py<br/>eine Ansicht pro Gerät"] --> DASH["Dashboard ASKOHEAT+<br/>in der Seitenleiste"]
```

Die Integration stellt das Dashboard **selbst** bereit
([`dashboard.py`](../../custom_components/askoheat_plus/dashboard.py)):

- Beim Einrichten des ersten Geräts registriert sie das Dashboard
  "ASKOHEAT+" (URL `/askoheat-plus`, Symbol `mdi:radiator`) in der
  Seitenleiste. Nach dem Löschen des letzten Geräts verschwindet es wieder.
- Die Lovelace-Konfiguration wird **bei jedem Abruf** aus der Entity-Registry
  gebaut ([`dashboard_views.py`](../../custom_components/askoheat_plus/dashboard_views.py)).
  Gerät hinzufügen, umbenennen, Bereich ändern: Die Ansichten passen sich
  ohne Skript und ohne Neustart an; offene Browser bekommen einen Hinweis
  zum Neuladen.
- Deaktivierte Entities (z. B. ein nicht angeschlossener Fühler T4) werden
  ausgelassen statt als "nicht verfügbar" angezeigt.

**Warum:** Bis v0.15.x erzeugte `dashboard/generate_dashboard.py` eine
YAML-Datei, die man in `configuration.yaml` eintragen musste; die Bilder
mussten von Hand nach `www/` kopiert werden. Der Marketplace installiert
aber nur `custom_components/askoheat_plus/` — bei einer Neuinstallation
fehlte das Dashboard deshalb komplett (aufgefallen bei der ersten
Installation bei einem Bekannten, 2026-12-04).

**Technik:** Das Dashboard ist eine Unterklasse von `LovelaceConfig`
(interne Klasse der Lovelace-Integration), eingetragen in
`hass.data[LOVELACE_DATA].dashboards` und als Lovelace-Panel registriert.
Das ist keine offizielle API. Schlägt es nach einem Home-Assistant-Update
fehl, protokolliert die Integration nur eine Warnung und läuft ansonsten
normal weiter.

## Bearbeiten und eigene Anpassungen

Das Dashboard läuft im Modus "YAML" und ist im UI **nicht bearbeitbar**
(es wird ja ständig neu erzeugt). Für eigene Anpassungen ein neues, eigenes
Dashboard anlegen → ⋮ → Bearbeiten → ⋮ → Rohdaten-Konfigurationseditor →
die Karten von hier übernehmen. Dieses
eigene Dashboard wird von Updates nicht mehr angefasst, passt sich aber auch
nicht mehr automatisch an neue Geräte an.

Dauerhafte Änderungen am Standard-Layout (Label-Positionen `SENSOR_ELEMENTS`/
`METER_ELEMENTS`, `hours_to_show`, `MOBILE_SHOW_IMAGES` usw.) gehören in
`dashboard_views.py`.

## Bilder

Die Bilder liegen im Integrationsordner unter
`custom_components/askoheat_plus/images/` und werden von der Integration
unter `/askoheat_plus_static/boiler-sensors.png` bzw. `…/boiler-meter.png`
ausgeliefert. Sie kommen also mit jeder Installation und jedem Update über
den Marketplace mit. (Früher: Kopie unter `www/askoheat_plus/`, weil der
`/local/`-Server keinen Symlinks aus `www/` heraus folgt — nicht mehr nötig.)

## Umstieg von v0.15.x

Wer das Dashboard früher selbst eingetragen hat, muss den alten Block aus
`configuration.yaml` **entfernen** und Home Assistant neu starten:

```yaml
lovelace:
  dashboards:
    askoheat-plus:      # <- diesen Eintrag löschen
      mode: yaml
      filename: askoheat_plus/dashboard/askoheat_plus_dashboard.yaml
```

Solange er existiert, legt die Integration ihr Dashboard nicht an (gleiche
URL) und schreibt eine Warnung ins Log. Die alte Kopie unter
`www/askoheat_plus/` kann gelöscht werden.

## Vorschau-Screenshots

`dashboard/preview.py` (siehe oben) liest die Ansichten jetzt direkt aus
Home Assistant (`lovelace/config`), statt aus der früheren YAML-Datei.
