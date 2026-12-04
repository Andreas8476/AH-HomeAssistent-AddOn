# ASKOHEAT+ für Home Assistant

<img src="docs/product_pics/RC_Einschrauber.png" alt="ASKOHEAT-RC+ Einschraubheizkörper" width="360">

[![Release](https://img.shields.io/github/v/release/Andreas8476/AH-HomeAssistent-AddOn)](https://github.com/Andreas8476/AH-HomeAssistent-AddOn/releases)
[![Marketplace/HACS](https://img.shields.io/badge/Marketplace%20%2F%20HACS-Standard--Katalog-41BDF5.svg)](https://hacs.xyz/docs/marketplace/)
[![Lizenz: MIT](https://img.shields.io/badge/Lizenz-MIT-blue.svg)](LICENSE)

Custom Integration für den [ASKOHEAT+](https://www.askoma.com) PV-Heizstab
(Hersteller Askoma). Sie spricht **lokal und ohne Cloud** direkt mit dem Gerät:
Werte lesen, steuern und alle Einstellungen der Geräte-Weboberfläche bequem in
Home Assistant bedienen.

*English summary: [below](#english-summary).*

## Was kann die Integration?

- **Lesen:** Temperaturen (Sensor 0–4), Heizleistung, Heizstufe, Status und
  Fehler des Geräts.
- **Steuern:** Heizstufe, Leistungsvorgabe, Einspeisewert und Notbetrieb,
  gesendet per HTTP PUT mit JSON. Das Gerät setzt gesendete Werte nach etwa
  60 Sekunden zurück, die Integration sendet sie deshalb automatisch erneut
  (Keep-Alive) und das Gerät zeigt dauerhaft „connected“.
- **Betriebsart wählen:** *Monitoring* (Home Assistant liest nur), *Manuell*
  (nur deine Werte) oder *Energiemanager* (Home Assistant regelt alles, mit
  Dauer-Heartbeat). Umschaltbar im Dashboard.
- **Einspeisewert verknüpfen:** Den Einspeisewert oder die Leistungsvorgabe
  direkt mit einem Zähler- oder Wechselrichter-Sensor verbinden, ohne
  Automation. Die Quelle wählst du im Dashboard oder unter „⋮ → Konfigurieren“.
- **Temperatur-Funktionen einstellen:** Wärmepumpenanforderung,
  Minimaltemperatur, Niedertarif, Einspeisewert, Leistungsvorgabe, Heizstufe
  und Legionellenschutz, jeweils mit Schalter, Temperatur und Zeitfenster.
- **Fertiges Dashboard:** mit Statuskacheln, allen Sendebefehlen an einer
  Stelle, Bildern des Heizstabs, Live-Werten und Verlaufsgrafen,
  automatisch für jedes Gerät erzeugt. Auch auf dem Smartphone gut bedienbar.
- **Mehrere Geräte** gleichzeitig, Gerätefamilie (ASKOHEAT 2.0 oder Classic)
  wird automatisch erkannt.
- **Einstellungen neu laden** per Knopfdruck, wenn etwas direkt in der
  Geräte-Weboberfläche geändert wurde.

<img src="docs/product_pics/HA_AH_Ausschnitt_Dashboard.png" alt="Dashboard mit Statuskacheln, Steuerung, Verlaufsgrafen und Heizstab-Bildern">

<img src="docs/product_pics/HA_AH_Ausschnitt_Einstellungen.png" alt="Geräteseite mit Betriebsart, Steuerung, Konfiguration und Diagnose">

<img src="docs/product_pics/HA_AH_Dashboard_Smartphone.png" alt="Dashboard auf dem Smartphone" width="320">

## So funktioniert es

```mermaid
flowchart LR
    subgraph HA["Home Assistant"]
        UI["Dashboard und<br/>Automationen"] <--> CC["ASKOHEAT+<br/>Custom Component"]
    end
    CC <-->|"HTTP, lokal im Heimnetz,<br/>keine Cloud"| DEV["ASKOHEAT+ Heizstab"]
    SRC["Zähler oder<br/>Wechselrichter"] -.->|"Einspeisewert"| CC
```

> [!NOTE]
> Die Integration spricht per **HTTP** direkt mit dem Heizstab, nicht über Modbus und nicht über eine Cloud.
> Details und das ausführliche Diagramm: [`03_architektur.md`](docs/de/03_architektur.md).

## Schnellstart

ASKOHEAT+ steht im Standard-Katalog des **Marketplace** (in Home Assistant ab
2026.11 eingebaut, früher als **HACS** nachzurüsten). Es ist kein
benutzerdefiniertes Repository und keine GitHub-Anmeldung nötig.

**Home Assistant 2026.11 oder neuer:**

1. **Einstellungen → Marketplace** öffnen (zwischen „Apps“ und „Dashboards“,
   nicht in der Seitenleiste). Beim ersten Mal den Community-Hinweis
   bestätigen.
2. **„ASKOHEAT+“** suchen, **Installieren** klicken und bestätigen.
3. Der Einrichtungsdialog öffnet sich: die IP-Adresse des Heizstabs eingeben,
   fertig. (Später: **Einstellungen → Geräte & Dienste → Integration
   hinzufügen → ASKOHEAT+**.)
4. Das Dashboard **„ASKOHEAT+“** erscheint automatisch in der Seitenleiste
   (ggf. die Seite im Browser einmal neu laden).

**Home Assistant 2026.10 oder älter (HACS):**

[![Repository in HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Andreas8476&repository=AH-HomeAssistent-AddOn&category=integration)

1. In **HACS** nach **„ASKOHEAT+“** suchen (oder den Knopf oben benutzen),
   **Herunterladen** klicken und Home Assistant neu starten.
2. **Einstellungen → Geräte & Dienste → Integration hinzufügen → ASKOHEAT+**,
   die IP-Adresse des Heizstabs eingeben, fertig. Das Dashboard
   **„ASKOHEAT+“** erscheint automatisch in der Seitenleiste.

> [!TIP]
> Findet die Suche ASKOHEAT+ nicht, ohne Marketplace/HACS installieren oder
> die Entwicklungs-Variante: siehe [Installation](docs/de/04_installation.md).
> Neue Version verfügbar? Sie erscheint unter **Einstellungen → Updates**,
> siehe [Aktualisieren](docs/de/13_aktualisieren.md).
>
> Wichtig: Unter **Einstellungen → Apps → Repositorys** lässt sich
> ASKOHEAT+ **nicht** hinzufügen, denn es ist eine Integration und keine App.

Änderungen je Version: [CHANGELOG.md](CHANGELOG.md).

## Hilfe und Fehler melden

- **Fehler und Wünsche:** als [Issue auf GitHub](https://github.com/Andreas8476/AH-HomeAssistent-AddOn/issues).
  Bitte Gerätemodell, Firmware-Version und die Version der Integration
  angeben.
- **Fragen und Austausch:** im [Beitrag im Home Assistant Forum](https://community.home-assistant.io/t/askoheat-askoma-pv-heating-element-custom-integration-local-no-cloud/1030960).

## English summary

Custom integration for the **ASKOHEAT+ PV heating element by Askoma**. It talks
to the device **locally, no cloud needed**.

- Read temperatures, heating power, heater step, status and errors
- Control heater step, load setpoint, feed-in value and emergency mode via
  HTTP PUT JSON (with automatic keep-alive, the device shows "connected")
- Choose the operating mode: *monitoring* (read only), *manual* (only your
  values) or *energy manager* (Home Assistant controls everything)
- Link the feed-in value or load setpoint to a meter/inverter sensor, no
  automation needed
- Configure all temperature functions of the device web UI (heat pump request,
  minimum temperature, low tariff, feed-in value, load setpoint, heater step,
  legionella protection)
- Ready-made dashboard (also usable on a smartphone) with status tiles, all
  send commands in one place, images and history graphs, several devices at once

**Install:** ASKOHEAT+ is in the default catalog of the **Marketplace** (built
into Home Assistant 2026.11 and newer, formerly the **HACS** add-on). Settings →
Marketplace → search **ASKOHEAT+** → Install → enter the device IP in the setup
dialog. The "ASKOHEAT+" dashboard then appears in the sidebar automatically.
No custom repository and no GitHub login needed. On Home Assistant
2026.10 or older, search for ASKOHEAT+ in HACS, download it and restart. It is
an integration, so it cannot be added under *Settings → Apps → Repositories*.

Documentation in English:
[`docs/en/`](docs/en/) (start with
[`01_overview.md`](docs/en/01_overview.md)).
Bugs and wishes: [GitHub issues](https://github.com/Andreas8476/AH-HomeAssistent-AddOn/issues).

This is a **private project, not official software of ASKOMA AG**. Askoma is not
involved and provides no support for it, please use GitHub issues or the forum.
Fully tested with a flange heater with 19 stages; a second device (5.2 kW
variant) runs read-only in monitoring mode because Solar Manager controls it.

## Repositories

- **[GitLab](https://gitlab.com/SyberAlf/ah-homeassistent-addon)** — Haupt-Repo für die Entwicklung.
- **[GitHub](https://github.com/Andreas8476/AH-HomeAssistent-AddOn)** — öffentlicher Spiegel, nötig für die HACS-Installation (HACS unterstützt nur GitHub). Beide enthalten denselben Stand.

## Autor

Entwickelt von **Andreas Stegemann** in Zusammenarbeit mit **Claude**
(Anthropic, Modell Sonnet 5) als Coding-Assistent.

> [!NOTE]
> Andreas ist Mitarbeiter der **ASKOMA AG** (Bützberg, Schweiz), Hersteller des
> ASKOHEAT+ und weiterer Heizelemente/Thermostate für Trink- und Heizungswasser
> (u.a. Produktlinien ASKOHEAT+ und ASKOFAMILY+, [askoma.com](https://www.askoma.com)).
> Dieses Projekt ist jedoch ein **privates Projekt für den Eigengebrauch** und
> **keine offizielle Software der ASKOMA AG** — es basiert auf öffentlich
> zugänglicher Herstellerdokumentation der REST-Schnittstelle (und der Modbus-
> Registerdoku für die Status-Bits). ASKOMA ist an diesem Projekt **nicht
> beteiligt** und leistet dafür **keinen Support**. Bitte wende dich bei Fragen
> oder Fehlern nicht an Askoma, sondern an das Forum oder die
> [Issues auf GitHub](https://github.com/Andreas8476/AH-HomeAssistent-AddOn/issues).

## Getestet

Voll getestet (Lesen und Steuern) mit einem **Flansch-Heizstab mit 19 Stufen**.
Ein zweites Gerät (5,2-kW-Variante) läuft nur lesend in der Betriebsart
Monitoring, weil es von einem anderen System (Solar Manager) gesteuert wird.
Rückmeldungen zu anderen Modellen sind willkommen.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
