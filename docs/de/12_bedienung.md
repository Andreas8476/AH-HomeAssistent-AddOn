# 12 — Bedienung der Integration

*[English version](../en/12_usage.md)*

Kurzer Rundgang mit Screenshots durch die Stellen, an denen man mit der
Integration im Alltag zu tun hat: Dashboard (auch auf dem Smartphone),
Betriebsart, Geräteseite, Rekonfiguration und die Verknüpfung mit einem
Zähler.

## Dashboard

![Dashboard](../product_pics/HA_AH_Ausschnitt_Dashboard.png)

Die automatisch generierte Dashboard-Ansicht (siehe
[11_dashboard.md](11_dashboard.md)) — eine Ansicht pro Gerät, erreichbar über
den Menüpunkt mit dem Heizstab-Symbol in der Seitenleiste. Auf dem Desktop
stehen drei Spalten nebeneinander:

- **Links, Status und Steuerung:** oben Kacheln mit Temperatur, Heizleistung,
  Heizstufe, Gerätestatus und der **Steuerverbindung** (zeigt
  `HTTP PUT JSON connected`, solange Home Assistant dem Gerät laufend Vorgaben
  sendet). Darunter die **Betriebsart**, die Karte **"Senden an den
  ASKOHEAT+"** (Ziel-Heizstufe, Leistungsvorgabe, Einspeisewert, deren Quellen
  und der Notbetrieb) und **"Alle Werte (Details)"**.
- **Mitte:** Temperaturverlauf, Heizleistung und die Temperatur-Funktionen.
- **Rechts:** Heizstab- und Zählerschrank-Bild mit Live-Werten.

### Auf dem Smartphone

![Dashboard auf dem Smartphone](../product_pics/HA_AH_Dashboard_Smartphone.png)

Auf schmalen Bildschirmen stapeln sich die Abschnitte untereinander: zuerst
die Kacheln und die Steuerung, danach Verlauf und Temperatur-Funktionen. Die
beschrifteten Bilder werden dort ausgeblendet, weil die Beschriftungen sonst
kaum lesbar sind; die Kacheln zeigen dieselben Werte.

## Betriebsart: wie weit steuert Home Assistant?

Die Auswahl **"Betriebsart"** steht oben im Dashboard, auf der Geräteseite und
im Dialog "Konfigurieren". Es gibt drei Stufen:

| Betriebsart | Was macht Home Assistant? | Wann sinnvoll? |
|---|---|---|
| **Monitoring** | Liest nur. Schreibt nie an den ASKOHEAT+, auch nicht den Notbetrieb. Verknüpfungen ruhen. | Ein anderer Regler (z. B. per Modbus) steuert, Home Assistant soll nur anzeigen. |
| **Manuell** | Sendet nur Werte, die du selbst setzt. Werte ungleich 0 werden gehalten (sonst verfallen sie nach 60 s), 0 wird nicht gesendet. Verknüpfungen ruhen. | Du willst von Hand testen oder steuern, ohne dass etwas automatisch geändert wird. |
| **Energiemanager** (Standard) | Regelt alles: Verknüpfungen aktiv, der zuletzt gesetzte Wert wird alle 15 s gesendet, auch bei 0. | Am ASKOHEAT+ ist der PTH-Wizard **"Home Assistant"** gewählt und Home Assistant ist der alleinige Energiemanager. |

> [!IMPORTANT]
> Als Energiemanager muss Home Assistant **dauerhaft** senden. Hört es auf, schaltet
> der ASKOHEAT+ nach 70 s die Heizung aus und startet nach 140 s neu (Standard-
> Zeiten). Deshalb sendet die Integration in dieser Betriebsart auch den Wert 0
> weiter. Wird Home Assistant nur zum Beobachten genutzt, auf **Monitoring**
> stellen.

Beim Umschalten lädt sich die Integration kurz neu. Zuvor gesendete Werte
verfallen am Gerät nach höchstens 60 s. Die Temperatur-Funktionen
(Installer-Einstellungen) bleiben in allen Betriebsarten änderbar, sie gelten
nicht als Steuerung. Technik: [02_api-referenz.md](02_api-referenz.md),
Abschnitt "Betriebsart".

## Geräteseite (Steuerung & Sensoren)

![Geräteseite](../product_pics/HA_AH_Ausschnitt_Einstellungen.png)

Die von Home Assistant automatisch erzeugte Geräteseite — erreichbar über
**Einstellungen → Geräte & Dienste → ASKOHEAT+** und dann Klick auf den
Gerätenamen (z.B. "SONNENBOOSTER 5,2 kW"). Home Assistant gruppiert die
Entities hier selbstständig nach Domäne: die Karte "Steuerung" zeigt die
**Betriebsart**, die schreibbaren `number`-Entities (Einspeisewert,
Leistungsvorgabe, Ziel-Heizstufe) und den Notbetrieb-Schalter, die Karte
"Sensoren" die read-only-Werte (Gerätestatus, Heizleistung, Heizstufe,
Pumpe, ...), die Karte "Konfiguration" die Installer-Einstellungen
(Temperatur-Funktionen, Zeitfenster, Legionellenschutz, Quellen für
Einspeisewert/Leistungsvorgabe, Button "Einstellungen neu laden"). Kein
eigenes UI dieser Integration — reine Home-Assistant-Standardansicht.

> [!TIP]
> Wurde etwas direkt in der Geräte-Weboberfläche geändert, zeigt Home Assistant den neuen Wert erst nach
> einem Druck auf den Button **"Einstellungen neu laden"** (Karte "Konfiguration"). Was du in Home Assistant
> änderst, ist sofort aktuell.

## Neu konfigurieren (Host/Port/Abfrageintervall ändern)

![Neu konfigurieren](../product_pics/HA_AH_Neu-Konfiguration.png)

Über **Einstellungen → Geräte & Dienste → ASKOHEAT+** → beim betreffenden
Gerät auf das **⋮**-Menü → **Neu konfigurieren**. Hier lassen sich Host/
IP-Adresse, Port und Abfrageintervall jederzeit nachträglich ändern, ohne
das Gerät neu einzurichten (siehe auch
[04_installation.md](04_installation.md)).

## Betriebsart und Verknüpfungen (Konfigurieren)

![Betriebsart und Verknüpfungen](../product_pics/HA_AH_Verbindungen.png)

Über **Einstellungen → Geräte & Dienste → ASKOHEAT+** → beim betreffenden
Gerät auf das **⚙**-Symbol ("Konfigurieren"). Hier lässt sich Einspeisewert
und/oder Leistungsvorgabe direkt mit einer beliebigen anderen Entity
verknüpfen (z.B. einem Zähler-/Wechselrichter-Sensor) — Entität auswählen,
mit OK bestätigen, fertig. Leer lassen für weiterhin rein manuelle
Steuerung. Darunter steht die **Betriebsart** (dieselbe Einstellung wie im
Dashboard). Die Verknüpfungen wirken nur in der Betriebsart *Energiemanager*.
Details/Funktionsweise: [10_automatisierung.md](10_automatisierung.md).
