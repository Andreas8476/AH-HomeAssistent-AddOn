# 14 — Community & Verbreitung

*[English version](../en/14_community.md)*

Wo das Projekt vorgestellt wurde, welcher Text dort stand und wo es als
Verzeichnis-Eintrag geführt wird. Neue Foren/Plattformen einfach in die
Tabelle und darunter als eigenen Abschnitt eintragen.

## Übersicht

| Wo | Link | Datum | Status |
|---|---|---|---|
| Home Assistant Community Forum (englisch), Kategorie "Share your Projects → Custom Integrations" | <https://community.home-assistant.io/t/askoheat-askoma-pv-heating-element-custom-integration-local-no-cloud/1030960> | 2026-10-29 | veröffentlicht, noch keine Antworten (Stand Veröffentlichung) |
| HACS-Standard-Store / Marketplace-Katalog | <https://github.com/hacs/default/pull/12952> | 2026-10-29 (gemergt 2026-11-02) | aufgenommen, ASKOHEAT+ ist im Standard-Katalog |

Weitere geplante Orte (noch nicht umgesetzt): deutschsprachiges
Home-Assistant-Forum, Photovoltaik-Foren (Bereich Heizstab/Eigenverbrauch),
Hinweis an Askoma mit der Bitte um Verlinkung.

## Wer antwortet, wo?

- **Fehler und Wünsche:** am liebsten als Issue auf GitHub
  (<https://github.com/Andreas8476/AH-HomeAssistent-AddOn/issues>).
- **Forum und Pull Request:** regelmäßig nach Rückfragen schauen und dort
  antworten. Die Pull Request bei `hacs/default` ist abgeschlossen (gemergt),
  sie muss nicht mehr verändert werden.
- **Bei Fehlern/Verbesserungswünschen aus den Antworten:** im Repo beheben,
  neues Release veröffentlichen (siehe [13_aktualisieren.md](13_aktualisieren.md)).

## Home Assistant Community Forum (englisch)

- **Titel:** `ASKOHEAT+ (Askoma PV heating element) custom integration – local, no cloud`
- **Kategorie:** Share your Projects → Custom Integrations
- **Tags:** energy, custom-template, heater
- **Angehängte Bilder:** `HA_AH_Ausschnitt_Dashboard.png`,
  `HA_AH_Ausschnitt_Einstellungen.png` (aus `product_pics/`)
- **Hinweis zum Text:** enthält die Angabe, dass die Integration mit
  Unterstützung von Claude (KI-Assistent) entwickelt wurde — gleichlautend
  mit dem README.

Veröffentlichter Text (Stand 2026-10-29, v0.10.1):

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

### Überarbeiteter Beitrag (Stand 2026-11-29, v0.15.2)

Dieser Text ersetzt den ersten Beitrag (Stift-Symbol unter dem Beitrag),
damit neue Leser den richtigen Stand sehen. Bearbeitungen lösen keine
Benachrichtigung aus, deshalb zusätzlich die kurze Antwort im Nachtrag unten.
Beim Bearbeiten die Bilder durch die neuen ersetzen:
`HA_AH_Ausschnitt_Dashboard.png`, `HA_AH_Dashboard_Smartphone.png` und
`HA_AH_Ausschnitt_Einstellungen.png` (aus `docs/product_pics/`).

Zu den getesteten Geräten: Voll getestet (Lesen und Steuern) ist nur der
Flansch-Heizstab mit 19 Stufen. Das zweite Gerät (5,2-kW-Variante) ist der
produktive Heizstab, wird von Solar Manager gesteuert und steht in der
Betriebsart Monitoring; dort wird bewusst nichts geschrieben.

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

### Nachtrag zum veröffentlichten Forumsbeitrag (Vorschlag)

Der oben veröffentlichte Text (2026-10-29) nennt noch das benutzerdefinierte
Repository. Seit 2026-11-02 steht ASKOHEAT+ im Standard-Katalog; eine kurze
Antwort unter dem Beitrag hält ihn aktuell (englisch, wie der Beitrag):

> **Update:** ASKOHEAT+ is now in the default catalog. On Home Assistant 2026.11
> and newer just open Settings → Marketplace, search for "ASKOHEAT+" and
> install it; on 2026.10 or older, search for it in HACS. No custom repository
> and no GitHub login needed. Current version: v0.15.2 (HTTP PUT JSON writes,
> operating modes monitoring / manual / energy manager, mobile-friendly
> dashboard).

## Deutschsprachiger Text (für deutsche Foren, noch nicht veröffentlicht)

**Titel:** `ASKOHEAT+ (Askoma PV-Heizstab) in Home Assistant – lokal, ohne Cloud`

```markdown
Hallo zusammen,

ich habe eine Integration für den **ASKOHEAT+ PV-Heizstab von Askoma** gebaut und möchte sie hier vorstellen. Sie spricht direkt mit dem Gerät über dessen lokale Schnittstelle, es wird keine Cloud gebraucht.

**Was sie kann**
- Alle Werte lesen: Temperaturen (Sensor 0–4), Heizleistung, Heizstufe, Status und Fehler
- Steuern: Heizstufe, Leistungsvorgabe, Einspeisewert, Notbetrieb
- Den Einspeisewert oder die Leistungsvorgabe direkt mit dem Zähler- oder Wechselrichter-Sensor verknüpfen, ganz ohne Automation. Die Quelle wählst du direkt im Dashboard.
- Alle Temperatur-Funktionen der Geräte-Weboberfläche in Home Assistant einstellen: Wärmepumpenanforderung, Minimaltemperatur, Niedertarif, Einspeisewert, Leistungsvorgabe, Heizstufe, Legionellenschutz (Schalter, Temperaturen, Zeitfenster, Fühler-Auswahl)
- Fertiges Dashboard mit Bildern des Heizstabs und Verlaufsgrafen, automatisch pro Gerät erzeugt
- Mehrere Geräte gleichzeitig

**Installation:** über den Marketplace (in Home Assistant ab 2026.11 eingebaut, früher HACS): einfach nach „ASKOHEAT+“ suchen und installieren, ASKOHEAT+ steht im Standard-Katalog. Bis Home Assistant 2026.10 funktioniert die Suche genauso in HACS. Updates erscheinen wie gewohnt unter Einstellungen → Updates. Die Schritt-für-Schritt-Anleitung liegt im Repo, auch für Einsteiger.

**Getestet** mit zwei Geräten (ein Flansch-Heizstab mit 19 Stufen und eine 5,2-kW-Variante). Über Rückmeldungen mit anderen Modellen freue ich mich besonders.

Repo, Doku und Screenshots: https://github.com/Andreas8476/AH-HomeAssistent-AddOn

Die Doku gibt es auf Deutsch und Englisch. Die Integration habe ich mit Unterstützung von Claude (KI-Assistent) entwickelt.

Fragen, Fehler und Wünsche gern hier oder als Issue auf GitHub.
```

## HACS-Standard-Store (heute: Marketplace-Katalog)

- **Pull Request:** <https://github.com/hacs/default/pull/12952> (Eintrag
  `Andreas8476/AH-HomeAssistent-AddOn` in der Datei `integration`).
- **Eingereicht:** 2026-10-29, mit Release v0.10.1 (nach den ersten grünen
  Läufen von HACS-Action und hassfest erstellt, wie es die Vorlage verlangt).
- **Aufgenommen:** 2026-11-02, gemergt nach dem Review von frenck. ASKOHEAT+
  steht seitdem im Standard-Katalog. Nutzer finden es direkt über die Suche im
  Marketplace (Home Assistant ab 2026.11) bzw. in HACS (bis 2026.10), ohne ein
  benutzerdefiniertes Repository einzutragen. [04_installation.md](04_installation.md)
  ist entsprechend angepasst.
- **Anmerkung des Reviewers (nicht blockierend):** `docs/` und `product_pics/`
  gehörten nicht in den Integrationsordner, weil sie bei jeder Installation
  mitkopiert werden (rund 2 MB). Umgesetzt in v0.15.1, beides liegt jetzt in
  `docs/` im Repo-Root.
- **Weitere Versionen:** brauchen keine neue Anfrage. Es genügt, ein neues
  GitHub-Release zu veröffentlichen ([13_aktualisieren.md](13_aktualisieren.md)).
- **Hinweis:** Seit Home Assistant 2026.11 ist HACS als **Marketplace** eingebaut
  (Entwicklerleitfaden: <https://contributors.home-assistant.io/marketplace/>).
  Der Katalog bleibt `hacs/default`.

## Neuen Ort eintragen (Vorlage)

```markdown
## <Name der Plattform>

- **Link:** <URL>
- **Datum:** <JJJJ-MM-TT>
- **Kategorie/Tags:** …
- **Besonderheiten:** (Regeln der Plattform, angehängte Bilder, …)
- **Text:** (veröffentlichten Text hier einfügen)
```
