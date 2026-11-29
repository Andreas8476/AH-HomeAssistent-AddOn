# 04 — Installation

*[English version](../en/04_installation.md)*

Zwei Repositories, ein Stand: **[GitLab](https://gitlab.com/SyberAlf/ah-homeassistent-addon)**
ist das Haupt-Repo, **[GitHub](https://github.com/Andreas8476/AH-HomeAssistent-AddOn)**
ist ein öffentlicher Spiegel — nötig, weil der **Marketplace (früher HACS) ausschließlich öffentliche
GitHub-Repositories** unterstützt ("Only public repositories hosted on GitHub
will be compatible with HACS.", laut offizieller HACS-Doku). Für die
Installation immer die GitHub-URL verwenden.

## Variante A: Installation über den Marketplace (empfohlen)

Seit **Home Assistant 2026.11** ist HACS fest eingebaut und heißt
**Marketplace**. ASKOHEAT+ steht im Standard-Katalog (aufgenommen im November
2026), ein benutzerdefiniertes Repository oder eine GitHub-Anmeldung ist dafür
**nicht** nötig. Hast du noch **Home Assistant 2026.10 oder älter**, nutze
stattdessen [Variante A2 (HACS)](#variante-a2-installation-über-hacs-home-assistant-202610-oder-älter).

```mermaid
flowchart LR
    A["Einstellungen →<br/>Marketplace"] --> B["ASKOHEAT+<br/>suchen"] --> C["Installieren"] --> D["Integration<br/>einrichten"]
```

### ASKOHEAT+ installieren

1. **Einstellungen → Marketplace** öffnen (der Eintrag liegt zwischen "Apps"
   und "Dashboards", **nicht** in der Seitenleiste; nur Administratoren haben
   Zugriff).
2. Beim ersten Mal den Hinweis zu Community-Inhalten bestätigen ("I understand
   the risks"). Solange das nicht bestätigt ist, kann Home Assistant nichts
   installieren oder aktualisieren.
3. Im Suchfeld **"ASKOHEAT+"** eingeben und den Eintrag öffnen.
4. **Installieren** klicken, die Version im Dialog prüfen und noch einmal
   **Installieren** bestätigen.
5. Direkt danach öffnet sich der Einrichtungsdialog der Integration, weiter
   mit [Einrichten](#einrichten-gilt-für-alle-installationsvarianten). Wenn du
   ihn schließt, geht es später über **Einstellungen → Geräte & Dienste →
   Integration hinzufügen → ASKOHEAT+**.

> [!NOTE]
> **Neustart:** Beim erstmaligen Installieren ist in der Regel kein Neustart
> nötig. Bei **Updates** schon; der Marketplace legt dafür eine Reparatur an
> (**Einstellungen → System → Reparaturen**), die Home Assistant auf Wunsch
> neu startet (siehe [13_aktualisieren.md](13_aktualisieren.md)).

> [!TIP]
> **Keine GitHub-Anmeldung nötig:** Inhalte aus dem Katalog lassen sich ohne
> GitHub-Verbindung installieren und aktualisieren. Die Verbindung brauchst du
> nur, um eigene Repositories per Link hinzuzufügen.

### Falls die Suche ASKOHEAT+ nicht findet

Dann das Repository einmalig per Link hinzufügen (hier ist die
GitHub-Verbindung nötig, der Marketplace führt dich durch die Anmeldung):

1. **Einstellungen → Marketplace → Über Link hinzufügen** (oben rechts).
2. **GitHub-Link:** `https://github.com/Andreas8476/AH-HomeAssistent-AddOn`
3. Bei Nachfrage als **Typ** `Integration` wählen und **Hinzufügen** klicken.
4. Das Repository öffnen und **Installieren** wählen.

> [!WARNING]
> **Achtung, nicht verwechseln:** Unter **Einstellungen → Apps →
> Repositorys** funktioniert die URL **nicht**. Dort lassen sich nur
> Supervisor-Apps eintragen (eigenständige Programme in einem Container,
> z.B. evcc). ASKOHEAT+ ist trotz des Namens des GitHub-Repositorys eine
> **Integration**, also Code, der direkt in Home Assistant läuft — und
> Integrationen kommen über den **Marketplace** (bzw. HACS).

## Variante A2: Installation über HACS (Home Assistant 2026.10 oder älter)

Gilt nur für Home Assistant **bis 2026.10**. Ab 2026.11 ist HACS im
Marketplace aufgegangen und lässt sich nicht mehr separat installieren (Home
Assistant blockiert es). Die Variante ist komplett von vorn beschrieben, auch
wenn du noch nie mit einem Terminal oder mit HACS gearbeitet hast:

- **A2.1:** Terminal-Zugriff einrichten (nur falls noch nicht vorhanden)
- **A2.2:** HACS installieren (nur falls noch nicht vorhanden)
- **A2.3:** ASKOHEAT+ über HACS installieren

```mermaid
flowchart LR
    A["Terminal-Zugriff<br/>nur falls nötig"] --> B["HACS installieren<br/>nur falls nötig"] --> C["ASKOHEAT+ in HACS<br/>suchen und herunterladen"] --> D["Home Assistant<br/>neu starten"] --> E["Integration<br/>einrichten"]
```

### A2.1 — Terminal-Zugriff einrichten (falls noch nicht vorhanden)

Voraussetzung: dein Home Assistant läuft als **Home Assistant OS** oder
**Supervised** (mit Add-on-Store). Prüfe das, indem du links in der
Seitenleiste nach **"Add-ons"** oder **"Add-on-Store"** unter
**Einstellungen** suchst — ist das nicht vorhanden (reines "Home Assistant
Container"/"Core"), überspringe diesen Schritt und nutze direkt die
terminallose Alternative weiter unten.

1. Links in der Seitenleiste auf **Einstellungen** klicken.
2. Dort auf **Add-ons** klicken.
3. Unten rechts auf den blauen Button **Add-on-Store** klicken.
4. Oben im Suchfeld **"Terminal"** eingeben.
5. Das Add-on **"Terminal & SSH"** anklicken (offizielles Home-Assistant-
   Add-on, kein Zusatz-Repository nötig). Falls es nicht auftaucht,
   funktioniert alternativ auch **"Advanced SSH & Web Terminal"** genauso —
   dafür muss ggf. erst ein zusätzliches Add-on-Repository hinzugefügt
   werden, siehe <https://github.com/hassio-addons/repository>.
6. Oben rechts auf **Installieren** klicken und warten, bis die Installation
   abgeschlossen ist (kann 1–2 Minuten dauern, ein Fortschrittsbalken zeigt
   den Stand).
7. Nach der Installation: den Schalter **"Beim Start starten"** aktivieren
   (empfohlen, damit das Terminal nach einem Neustart automatisch verfügbar
   ist), danach oben auf **Starten** klicken.
8. In der linken Seitenleiste erscheint jetzt ein neuer Menüpunkt
   (**"Terminal"** bzw. **"SSH & Web Terminal"**). Anklicken öffnet eine
   Kommandozeile direkt im Browser — dort im nächsten Schritt den
   HACS-Installationsbefehl eingeben.

### A2.2 — HACS installieren (falls noch nicht vorhanden)

Falls in deiner Home Assistant Instanz unter **Einstellungen → Geräte &
Dienste** noch kein "HACS" auftaucht:

1. Im Terminal aus A2.1 (oder per SSH, falls du das bevorzugst) folgenden
   Befehl eingeben und mit Enter bestätigen:
   ```sh
   wget -O - https://get.hacs.xyz | bash -
   ```
   Das Skript lädt HACS herunter und richtet es automatisch ein. Am Ende
   sollte eine Erfolgsmeldung erscheinen.

   **Alternative ganz ohne Terminal-Add-on:** HACS-ZIP von
   <https://github.com/hacs/integration/releases/latest> herunterladen, den
   darin enthaltenen Ordner `hacs` über das **"File editor"**-Add-on (oder per
   Samba/Netzwerkfreigabe) nach `<config>/custom_components/hacs/`
   hochladen/kopieren. Ausführliche, bebilderte Anleitung:
   <https://hacs.xyz/docs/use/download/download/>.
2. Home Assistant neu starten: **Einstellungen → System → Neu starten**
   (oder auf diesem Host per Terminal: `ha core restart`).
3. Nach dem Neustart: **Einstellungen → Geräte & Dienste → Integration
   hinzufügen** (blauer Button unten rechts) → **"HACS"** eingeben und
   auswählen.
4. Dem Einrichtungsdialog folgen — HACS verlangt eine Anmeldung über ein
   **GitHub-Konto** (falls noch keins vorhanden: kostenlos anlegbar unter
   <https://github.com/signup>). Der Dialog zeigt einen Code an; diesen auf
   <https://github.com/login/device> eingeben und den HACS-Zugriff im
   Browser bestätigen.
5. Nach Abschluss erscheint **"HACS"** als neuer Menüpunkt in der
   Seitenleiste.

Ausführliche, aktuelle Anleitung falls etwas abweicht: <https://hacs.xyz/docs/use/download/download/>.

### A2.3 — ASKOHEAT+ installieren

1. In der Seitenleiste **HACS** öffnen und nach **"ASKOHEAT+"** suchen
   (ASKOHEAT+ steht seit November 2026 im HACS-Standard-Katalog, ein
   benutzerdefiniertes Repository ist nicht mehr nötig).
2. Öffnen → **Herunterladen/Download** → aktuellste Version wählen → installieren.
3. Home Assistant neu starten, wenn HACS danach fragt (`ha core restart`).

> [!TIP]
> Findet die HACS-Suche ASKOHEAT+ nicht (z.B. weil der Katalog noch nicht
> aktualisiert ist), das Repository als **benutzerdefiniertes Repository**
> eintragen: HACS → ⋮ (oben rechts) → **Benutzerdefinierte Repositories** →
> URL `https://github.com/Andreas8476/AH-HomeAssistent-AddOn`, Kategorie
> `Integration` → **Hinzufügen**. Danach wie oben suchen und herunterladen.

## Einrichten (gilt für alle Installationsvarianten)

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen**.
2. **"ASKOHEAT+"** suchen und auswählen.
3. Formular ausfüllen:

   | Feld | Pflicht | Default | Beispiel |
   |---|---|---|---|
   | Host / IP-Adresse | ja | — | `192.168.20.54` |
   | Port | nein | `80` | |
   | Abfrageintervall (Sekunden) | nein | `30` | 10–300s |

4. Absenden — die Integration testet die Verbindung (`gethome.json`) sofort.
   Bei Erfolg wird das Gerät mit Modellname als Titel angelegt, inkl. aller
   Entities (Sensoren, Schalter, Zahlen-, Zeit- und
   Auswahlfelder, siehe [05_entities.md](05_entities.md)).

### Host/Port/Abfrageintervall später ändern

Nicht nur bei der Ersteinrichtung möglich — auch danach jederzeit anpassbar,
ohne die Integration zu entfernen und neu einzurichten:

1. **Einstellungen → Geräte & Dienste → ASKOHEAT+** öffnen.
2. Bei der Geräte-Kachel die drei Punkte (⋮) → **"Neu konfigurieren"**
   ("Reconfigure").
3. Werte anpassen, absenden — die Integration testet die neue Verbindung
   genauso wie beim Ersteinrichten und lädt sich danach automatisch neu.

> [!IMPORTANT]
> Beim Neu-Konfigurieren muss unter der neuen Adresse dasselbe
> physische Gerät antworten (gleiche Geräte-ID) wie beim ursprünglichen Setup —
> sonst bricht der Dialog mit einer Fehlermeldung ab. Für ein komplett anderes
> Gerät stattdessen eine zweite, separate Integration einrichten (siehe
> "Mehrere Heizstäbe" unten).

### Mehrere Heizstäbe einbinden

Jeder ASKOHEAT+ wird als eigene Integrationsinstanz eingerichtet — einfach
**Einstellungen → Geräte & Dienste → Integration hinzufügen → "ASKOHEAT+"**
erneut durchlaufen (Abschnitt "Einrichten") mit der Adresse des zweiten Geräts. Danach für
eine eigene Dashboard-Ansicht je Gerät:
[`dashboard/generate_dashboard.py`](../../dashboard/generate_dashboard.py)
ausführen, siehe [11_dashboard.md](11_dashboard.md).

### Ein Gerät entfernen

**Einstellungen → Geräte & Dienste → ASKOHEAT+** → betroffenes Gerät → ⋮ →
**Löschen**. Home Assistant entfernt dabei automatisch das Gerät und alle
zugehörigen Entitäten aus der Registry — kein manuelles Aufräumen nötig.
(Reine Verlaufsdaten in der Recorder-Datenbank bleiben bewusst erhalten,
das ist normales Home-Assistant-Verhalten.) Danach ggf.
`generate_dashboard.py` erneut laufen lassen, damit die Ansicht des
entfernten Geräts auch aus dem Dashboard verschwindet.

## Variante B: Manuelle Installation (ohne Marketplace/HACS)

1. Repository herunterladen (GitHub- oder GitLab-Link, z.B. "Download ZIP"
   bzw. `git clone`).
2. Den Ordner `custom_components/askoheat_plus/` aus dem Repo nach
   `<HA-Konfigurationsordner>/custom_components/askoheat_plus/` kopieren.
3. Home Assistant neu starten.
4. Weiter wie oben ab "Einrichten".

## Variante C: Lokale Entwicklung auf diesem Host (aktueller Stand)

Der Code liegt bereits unter `/homeassistant/askoheat_plus/` und ist per
Symlink in `custom_components/` eingehängt (siehe [03_architektur.md](03_architektur.md)) —
für diesen Host ist nichts zu installieren, nur:

1. `ha core check` (Konfiguration validieren)
2. `ha core restart`
3. Weiter wie oben ab "Einrichten"

## Voraussetzungen

- ASKOHEAT+ Gerät im selben lokalen Netz wie Home Assistant, per HTTP erreichbar
  (Standardport 80), keine Authentifizierung notwendig.
- Keine zusätzlichen Python-Pakete (`requirements: []` im Manifest) — es wird
  nur die von Home Assistant bereits mitgebrachte `aiohttp`-Bibliothek genutzt.
- Für Variante A (Marketplace, Home Assistant 2026.11 oder neuer): nichts
  Weiteres, auch kein GitHub-Konto (nur für eigene Repositories per Link).
- Für Variante A2 (HACS, Home Assistant 2026.10 oder älter), falls HACS noch
  nicht installiert ist: ein Terminal-Add-on ("Advanced SSH & Web Terminal"
  o.ä., aus dem Add-on-Store) **oder** Zugriff auf den "File editor"/Samba für
  die terminallose Alternative — plus ein GitHub-Konto zur HACS-Anmeldung
  (unabhängig vom eigenen ASKOHEAT+-Repo). Ist HACS schon installiert, entfällt das.
