# 11 — Dashboard (Phase 3)

*[English version](../en/11_dashboard.md)*

## Was es ist

Ein eigenes, per YAML versioniertes Lovelace-Dashboard "ASKOHEAT+"
(`dashboard/askoheat_plus_dashboard.yaml` im Repo) — **eine eigene Ansicht
(View/Tab) pro eingerichtetem ASKOHEAT+-Gerät**, mit zwei `picture-elements`-
Karten je Ansicht, die Andreas' eigene Askoma-Renderbilder als Hintergrund
zeigen und Live-Werte als Overlay-Labels direkt auf dem Bild positionieren:

- **Karte 1** (`dashboard/images/boiler-sensors.png`): Temperatursensoren
  0–4 (Sensor 0 = immer am Heizstab) sowie die aktuelle Heizleistung, plus
  eine Zeile mit dem Zeitpunkt der letzten Aktualisierung ("Herzschlag") und
  der Geräte-IP-Adresse.
- **Karte 2** (`dashboard/images/boiler-meter.png`): Ziel-Heizstufe am Tank,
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
> oben zeigen dieselben Werte. In `generate_dashboard.py` lässt sich das mit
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
gewünschte Standard-Zeitraum, im UI-Karteneditor jederzeit änderbar (wird
aber wie die Label-Positionen bei einem erneuten Skript-Lauf überschrieben —
für eine dauerhafte Änderung `HISTORY_TEMPERATURE_KEYS`/`HISTORY_LOAD_KEY`
bzw. den `hours_to_show`-Wert direkt in `generate_dashboard.py` anpassen).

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

## Mehrere Heizstäbe: automatisch generiert, nicht von Hand gepflegt

So entsteht das Dashboard:

```mermaid
flowchart LR
    CE[".storage/core.config_entries<br/>eingerichtete Geräte"] --> GEN
    ER[".storage/core.entity_registry<br/>Entity-IDs"] --> GEN
    GEN["generate_dashboard.py"] --> Y["askoheat_plus_dashboard.yaml<br/>eine Ansicht pro Gerät"] --> RS["ha core restart"] --> DASH["Dashboard ASKOHEAT+<br/>in der Seitenleiste"]
```

**Das Problem:** Lovelace-YAML kann nicht "für jedes ASKOHEAT+-Gerät eine
Karte" generisch ausdrücken — `picture-elements`-Elemente brauchen konkrete
Entity-IDs, und die hängen vom Artikelnamen des jeweiligen Geräts ab (der
erst nach dem Einrichten bekannt ist). Zwei Geräte können dabei sogar
unterschiedlich benannte IDs für dasselbe Feld bekommen (z.B. mit/ohne
Bereichs-Präfix, je nachdem ob dem Gerät beim Erstellen der Entities schon
ein Home-Assistant-Bereich zugewiesen war) — von Hand pflegen ist also
sowohl mühsam als auch fehleranfällig.

**Die Lösung:** [`dashboard/generate_dashboard.py`](../../../../dashboard/generate_dashboard.py) —
ein Skript, das `askoheat_plus_dashboard.yaml` **komplett neu erzeugt**,
indem es direkt in Home Assistants eigener Registry
(`.storage/core.config_entries` + `.storage/core.entity_registry`) nachschaut,
welche ASKOHEAT+-Geräte aktuell eingerichtet sind, und für jedes automatisch
eine eigene Ansicht mit den korrekten Entity-IDs baut.

```sh
python3 /homeassistant/askoheat_plus/dashboard/generate_dashboard.py
ha core check && ha core restart
```

**Wann ausführen:** nach jedem Hinzufügen, Entfernen oder Umbenennen eines
ASKOHEAT+-Geräts. Das Skript überschreibt die Datei jedes Mal komplett neu
aus dem aktuellen Registry-Stand — keine Handbearbeitung nötig, aber auch
keine von Hand vorgenommenen Anpassungen (z.B. verschobene Label-Positionen)
bleiben über einen Neu-Lauf hinweg erhalten. Wer Positionen dauerhaft anders
haben möchte, passt die Koordinaten-Konstanten (`SENSOR_ELEMENTS`,
`METER_ELEMENTS`) direkt im Skript an, nicht in der generierten YAML-Datei.

**Warum ein Skript statt einer generischen Lovelace-Karte/Custom-Card:** Eine
"für-jedes-Gerät"-Logik direkt in Lovelace würde eine eigene JavaScript-
Custom-Card erfordern (deutlich mehr Aufwand/Wartung als ein 150-Zeilen-
Python-Skript, das man bei Bedarf einmal laufen lässt).

## Warum ein eigenes YAML-Dashboard (statt UI-Dashboard)

Alle bisherigen Dashboards in diesem HA-Setup (`stegi-home`,
`solar-manager-v2`, `home-uebersicht`) sind UI-verwaltet
(`.storage/lovelace.*`). Für ASKOHEAT+ gibt es stattdessen ein **eigenes,
separates YAML-Mode-Dashboard**, registriert über einen neuen `lovelace:`-
Block in `configuration.yaml`:

```yaml
lovelace:
  dashboards:
    askoheat-plus:
      mode: yaml
      filename: askoheat_plus/dashboard/askoheat_plus_dashboard.yaml
      title: ASKOHEAT+
      icon: mdi:radiator
      show_in_sidebar: true
```

Vorteil: komplett versioniert im Projekt-Repo (passt zum "alles an einem
Ort"-Prinzip), rührt die bestehenden UI-Dashboards nicht an.

## Bilder müssen zusätzlich nach `www/` kopiert werden

> [!WARNING]
> **Einschränkung, die die ursprüngliche Symlink-Idee (wie bei
> `custom_components/`) verhindert hat:** Home Assistants statischer
> Datei-Server (`/local/` → `<config>/www/`) folgt aus Sicherheitsgründen
> **keinen Symlinks, die aus `www/` herauszeigen** — ein Versuch, die Bilder
> nur per Symlink aus `dashboard/images/` nach `www/askoheat_plus/`
> einzuhängen, ergab durchgehend `404`.

Deshalb: die Bilder liegen **zusätzlich als echte Kopie** unter
`/homeassistant/www/askoheat_plus/` (nicht Teil des Git-Repos, da außerhalb
von `/homeassistant/askoheat_plus/`). Die Master-Kopien im Repo bleiben unter
`dashboard/images/`. **Bei Änderung der Bilder: erneut nach
`www/askoheat_plus/` kopieren:**

```sh
cp /homeassistant/askoheat_plus/dashboard/images/*.png /homeassistant/www/askoheat_plus/
```

## Positionen anpassen

Im Lovelace-UI (nicht im YAML-Editor, siehe oben — wird beim nächsten
Skript-Lauf überschrieben): Dashboard "ASKOHEAT+" öffnen → gewünschte
Geräte-Ansicht/Tab → Stift-Symbol → betroffene `picture-elements`-Karte →
Element auswählen → per Drag&Drop verschieben. Für dauerhafte Änderungen:
Koordinaten in `dashboard/generate_dashboard.py` (`SENSOR_ELEMENTS`/
`METER_ELEMENTS`) anpassen.

## Für andere Nutzer (HACS-Installation)

`generate_dashboard.py` braucht Lese-Zugriff auf
`/homeassistant/.storage/core.config_entries` und `core.entity_registry` —
läuft also direkt auf dem HA-Host (per Terminal-Add-on, siehe
[04_installation.md](04_installation.md)). Vor der Ausführung: eigene Bilder
(oder Andreas' Originale, `dashboard/images/`) nach `www/askoheat_plus/`
kopieren — das passiert nicht automatisch durch HACS.
