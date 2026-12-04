"""Aufbau des ASKOHEAT+-Dashboards (reine Daten, keine Home-Assistant-Imports).

Erzeugt die Lovelace-Konfiguration mit einer Sections-Ansicht pro
eingerichtetem ASKOHEAT+-Gerät. Wird von dashboard.py zur Laufzeit aufgerufen,
sodass das Dashboard ohne Skript, YAML-Datei oder Neustart immer zu den
aktuell eingerichteten Geräten passt (bis v0.15.x: dashboard/generate_dashboard.py).

Ein Gerät ist ein Dict {"title", "host", "entities"}; "entities" bildet den
unique_id-Suffix (z. B. "temperature_sensor_0") auf die aktuelle entity_id ab.
"""

from __future__ import annotations

import re
import unicodedata

# (unique_id-Suffix, Label-Präfix, top%, left%, Hintergrundfarbe) für das
# Heizstab-/Wendel-Bild. Layout nach Andreas' Skizze (Pfeile auf Screenshot):
# T0 sitzt rechts neben dem eigentlichen ASKOHEAT+-Heizelement (die kleine
# orangene Wendel bei ~49-73% links / 63-70% oben, unterhalb der großen
# Wärmetauscher-Wendel, neben dem Sensor-Puck); T1-T4 sind sauber
# rechtsbündig mit T0 ausgerichtet (dieselbe left%-Spalte); die
# Heizleistung sitzt mittig unter dem Heizelement. Alle Positionen
# pixelgenau gegen dashboard/images/boiler-sensors.png (398x502) verifiziert.
SENSOR_ELEMENTS = [
    ("temperature_sensor_4", "T4: ", 10, 76, "rgba(0, 0, 0, 0.65)"),
    ("temperature_sensor_3", "T3: ", 24, 76, "rgba(0, 0, 0, 0.65)"),
    ("temperature_sensor_2", "T2: ", 38, 76, "rgba(0, 0, 0, 0.65)"),
    ("temperature_sensor_1", "T1: ", 52, 76, "rgba(0, 0, 0, 0.65)"),
    ("temperature_sensor_0", "T0: ", 65, 76, "rgba(0, 0, 0, 0.65)"),
    ("heater_load", "⚡ ", 88, 54, "rgba(120, 20, 20, 0.75)"),
]

# (unique_id-Suffix, Label-Präfix, top%, left%) für das Zählerschrank-Bild.
# "Stufe" ist an heater_step (Ist-Wert) gebunden statt an heater_step_target
# (Soll-Wert): Bei aktivem Notbetrieb steuert das Gerät die Heizstufe selbst,
# ohne die Ziel-Heizstufen-Entity zu ändern — mit heater_step_target blieb
# die Anzeige dabei fälschlich stehen (Feedback von Andreas nach Live-Test
# mit Notbetrieb). Position rechts neben dem Tank auf der freien Wand-/
# Bodenfläche, weg vom ASKOHEAT+-Heizelement bei ~21-23% links / 68-71% oben
# in dashboard/images/boiler-meter.png.
METER_ELEMENTS = [
    ("heater_step", "Stufe: ", 76, 42),
    ("load_setpoint", "Vorgabe: ", 18, 70),
    ("load_feedin", "Einspeisung: ", 60, 68),
]

# Entities für die beiden Verlaufs-Grafen am Ende jeder Ansicht (Wunsch von
# Andreas: Temperaturverlauf Sensor 0-4 + Heizleistungsverlauf, Standard 24h).
HISTORY_TEMPERATURE_KEYS = [f"temperature_sensor_{i}" for i in range(5)]
HISTORY_LOAD_KEY = "heater_load"

# Karte "Temperatur-Funktionen", aufgebaut wie die gleichnamige Kachel der
# Geräte-Weboberfläche (Wunsch von Andreas, 2026-10-29): pro Funktion ein
# Abschnitt mit Aktiviert-Schalter, Temperatur und ggf. Zeitfenster.
# (Abschnittstitel, [(unique_id-Suffix, Kurzname), ...]); ein Abschnitt mit
# Titel None wird ohne Überschrift ausgegeben.
TEMPERATURE_FUNCTION_SECTIONS = [
    (None, [("temperature_sensor_select", "Fühler (alle Funktionen)")]),
    ("Wärmepumpenanforderung / Notbetrieb", [
        ("heat_pump_request_enabled", "Aktiviert"),
        ("heat_pump_request_target_temperature_set", "Temperatur"),
    ]),
    ("Heizen auf Minimaltemperatur", [
        ("minimum_temperature_enabled", "Aktiviert"),
        ("minimum_temperature_set", "Temperatur"),
    ]),
    ("Heizen während der Niedertarifzeit", [
        ("low_tariff_enabled", "Aktiviert"),
        ("low_tariff_target_temperature_set", "Temperatur"),
        ("low_tariff_start_time_set", "Von"),
        ("low_tariff_end_time_set", "Bis"),
    ]),
    ("Temperatur bei Einspeisewert", [
        ("feedin_temperature_enabled", "Aktiviert"),
        ("load_temperature_set", "Temperatur (gemeinsam mit Leistungsvorgabe)"),
        ("feedin_window_start_time_set", "Von"),
        ("feedin_window_end_time_set", "Bis"),
    ]),
    ("Temperatur bei Leistungsvorgabe", [
        ("setpoint_temperature_enabled", "Aktiviert"),
        ("load_temperature_set", "Temperatur (gemeinsam mit Einspeisewert)"),
    ]),
    ("Temperatur bei Heizstufe", [
        ("heater_step_temperature_enabled", "Aktiviert"),
        ("heater_step_temperature_set", "Temperatur"),
    ]),
    ("Legionellenschutz", [
        ("legio_enabled", "Aktiviert"),
        ("legio_target_temperature_set", "Temperatur"),
        ("legio_sensor_select", "Fühler"),
        ("legio_interval_select", "Intervall"),
        ("legio_activation_time_set", "Startzeit"),
        ("legio_heatup_limit_set", "Zeitbegrenzung"),
    ]),
    (None, [("reload_settings", "Einstellungen vom Gerät neu laden")]),
]


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "device"


# Auf schmalen Bildschirmen (Smartphone) sind die beschrifteten Bilder kaum
# lesbar (Labels überlappen, Schrift zu klein). Die Kacheln oben zeigen
# dieselben Werte, daher werden die Bilder dort ausgeblendet. True = auch auf
# dem Smartphone anzeigen (dann ganz unten).
MOBILE_SHOW_IMAGES = False
MOBILE_MAX_WIDTH_PX = 600

# Kacheln "Status": (unique_id-Suffix, Name, Icon, volle Breite)
STATUS_TILES = [
    ("temperature_sensor_0", "Temperatur", None, False),
    ("heater_load", "Heizleistung", None, False),
    ("heater_step", "Heizstufe (Ist)", None, False),
    ("error_status", "Gerätestatus", None, False),
    ("control_connection", "Steuerverbindung", None, True),
]

# Karte "Senden an den ASKOHEAT+": alles, was Home Assistant an das Gerät
# schreibt (Vorgaben, Quellen der Verknüpfung, Notbetrieb).
COMMAND_ENTITIES = [
    ("heater_step_target", "Ziel-Heizstufe"),
    ("load_setpoint", "Leistungsvorgabe"),
    ("setpoint_source_select", "↳ Leistungsvorgabe Quelle"),
    ("load_feedin", "Einspeisewert"),
    ("feedin_source_select", "↳ Einspeisewert Quelle"),
    ("emergency_mode", "Notbetrieb"),
]

# Karte "Alle Werte (Details)": reine Anzeige-Werte (Fallback zu den Bildern).
DETAIL_ENTITIES = [
    ("error_status", "Gerätestatus"),
    ("heater_step", "Heizstufe (Ist)"),
    ("heater_load", "Heizleistung"),
    ("temperature_sensor_0", "Temperatur T0"),
    ("temperature_sensor_1", "Temperatur T1"),
    ("temperature_sensor_2", "Temperatur T2"),
    ("temperature_sensor_3", "Temperatur T3"),
    ("temperature_sensor_4", "Temperatur T4"),
    ("control_connection", "Verbindung"),
]

MODE_EXPLANATION = """{% set m = states('MODE_ENTITY') %}
{% set d = {
  'monitoring': ('👁 Monitoring', 'HA liest nur und schreibt nie an den ASKOHEAT+.'),
  'manual': ('✋ Manuell', 'HA sendet nur Werte, die du selbst setzt.'),
  'energy_manager': ('⚡ Energiemanager', 'HA regelt alles und sendet dauerhaft.')
} %}
{% set i = d.get(m, (m, '')) %}
**Aktiv: {{ i[0] }}** – {{ i[1] }}

<details>
<summary>Alle Betriebsarten erklärt</summary>

- 👁 **Monitoring** – Liest nur und schreibt **nie** an den ASKOHEAT+ (auch kein Notbetrieb). Ein anderer Regler, z. B. per Modbus, steuert ungestört.
- ✋ **Manuell** – Sendet nur Werte, die **du selbst** setzt. Werte ungleich 0 werden gehalten (sonst verfallen sie nach 60 s), 0 wird nicht gesendet. Keine Verknüpfung, nichts ändert sich automatisch.
- ⚡ **Energiemanager** – HA regelt **alles** (am Gerät Wizard „Home Assistant“ wählen). Verknüpfungen aktiv, der letzte Wert wird alle 15 s gesendet, auch bei 0 — sonst schaltet das Gerät nach 70 s ab.

Beim Wechsel lädt die Integration kurz neu; zuvor gesendete Werte verfallen am Gerät nach höchstens 60 s. Die Quellen-Auswahl (Einspeisewert/Leistungsvorgabe) wirkt nur im Energiemanager-Modus. Die Temperatur-Funktionen (Installer-Einstellungen) bleiben in allen Betriebsarten änderbar.

</details>"""


def _rows(ents: dict, spec: list[tuple[str, str]]) -> list[dict]:
    """Entities-Karten-Zeilen für alle auf diesem Gerät vorhandenen Entities."""
    return [{"entity": ents[suffix], "name": name} for suffix, name in spec if suffix in ents]


def _state_label(ents: dict, suffix: str, prefix: str, top: float, left: float, bg: str) -> dict | None:
    if suffix not in ents:
        return None  # Entity auf diesem Gerät nicht vorhanden, still überspringen
    return {
        "type": "state-label",
        "entity": ents[suffix],
        "prefix": prefix,
        "style": {
            "top": f"{top}%",
            "left": f"{left}%",
            "color": "white",
            "background-color": bg,
            "padding": "2px 6px",
            "border-radius": "6px",
            "font-weight": "bold",
            "font-size": "12px",
        },
    }


def _desktop_only(card: dict) -> dict:
    """Karte auf schmalen Bildschirmen ausblenden (siehe MOBILE_SHOW_IMAGES)."""
    if not MOBILE_SHOW_IMAGES:
        card["visibility"] = [
            {"condition": "screen", "media_query": f"(min-width: {MOBILE_MAX_WIDTH_PX + 1}px)"}
        ]
    return card


def build_view(device: dict, image_base: str) -> dict:
    """Eine Sections-Ansicht pro Gerät: Spalten stapeln sich auf dem Smartphone von selbst."""
    ents = device["entities"]
    title = device["title"]

    # --- Abschnitt 1: Status + Steuerung --------------------------------
    # Herzschlag aus der last_update-Diagnose-Entity (siehe coordinator.py/
    # sensor.py): last_updated eines gewöhnlichen Sensors ändert sich nur bei
    # einer echten Wertänderung, nicht bei jedem Poll.
    info_lines = []
    if "last_update" in ents:
        info_lines.append(
            "🔄 Zuletzt aktualisiert: vor "
            "{{ relative_time(as_datetime(states('" + ents["last_update"] + "'))) }}"
        )
    if device.get("host"):
        info_lines.append(f"📡 Gerät: `{device['host']}`")

    status: list[dict] = [
        {"type": "heading", "heading": title, "heading_style": "title", "icon": "mdi:radiator"},
    ]
    if info_lines:
        status.append({"type": "markdown", "content": "  \n".join(info_lines)})
    for suffix, name, icon, full in STATUS_TILES:
        if suffix not in ents:
            continue
        tile = {"type": "tile", "entity": ents[suffix], "name": name,
                "grid_options": {"columns": "full" if full else 6}}
        if icon:
            tile["icon"] = icon
        status.append(tile)

    status.append({"type": "heading", "heading": "Steuerung", "heading_style": "subtitle",
                   "icon": "mdi:remote"})
    mode_entity = ents.get("control_mode")
    if mode_entity:
        status.append({
            "type": "entities", "title": "Betriebsart", "show_header_toggle": False,
            "entities": [{"entity": mode_entity, "name": "Wie weit steuert Home Assistant?"}],
        })
        status.append({"type": "markdown",
                       "content": MODE_EXPLANATION.replace("MODE_ENTITY", mode_entity)})
    command_rows = _rows(ents, COMMAND_ENTITIES)
    if command_rows:
        status.append({"type": "entities", "title": "Senden an den ASKOHEAT+",
                       "show_header_toggle": False, "entities": command_rows})
    status.append({"type": "entities", "title": "Alle Werte (Details)",
                   "show_header_toggle": False, "entities": _rows(ents, DETAIL_ENTITIES)})

    # --- Abschnitt 2: Verlauf + Temperatur-Funktionen -------------------
    history: list[dict] = [
        {"type": "heading", "heading": "Verlauf", "heading_style": "subtitle", "icon": "mdi:chart-line"}
    ]
    temp_entities = [ents[k] for k in HISTORY_TEMPERATURE_KEYS if k in ents]
    if temp_entities:
        history.append({"type": "history-graph", "title": "Temperaturen T0–T4",
                        "hours_to_show": 24, "entities": temp_entities})
    if HISTORY_LOAD_KEY in ents:
        history.append({"type": "history-graph", "title": "Heizleistung",
                        "hours_to_show": 24, "entities": [ents[HISTORY_LOAD_KEY]]})

    function_rows: list[dict] = []
    for section_title, rows in TEMPERATURE_FUNCTION_SECTIONS:
        present = _rows(ents, rows)
        if not present:
            continue
        if section_title:
            function_rows.append({"type": "section", "label": section_title})
        function_rows.extend(present)
    functions: list[dict] = []
    if function_rows:
        functions = [
            {"type": "heading", "heading": "Temperatur-Funktionen", "heading_style": "subtitle",
             "icon": "mdi:thermometer-auto"},
            {"type": "entities", "show_header_toggle": False, "entities": function_rows},
        ]

    # --- Abschnitt 3: Bilder (nur Desktop, siehe MOBILE_SHOW_IMAGES) -----
    sensor_elements = [
        e for e in (_state_label(ents, *args) for args in SENSOR_ELEMENTS) if e
    ]
    meter_elements = [
        e for e in (
            _state_label(ents, suffix, prefix, top, left, "rgba(0, 0, 0, 0.65)")
            for suffix, prefix, top, left in METER_ELEMENTS
        ) if e
    ]
    images: list[dict] = [
        _desktop_only({"type": "heading", "heading": "Temperaturen & Leistung",
                       "heading_style": "subtitle", "icon": "mdi:thermometer"}),
        _desktop_only({"type": "picture-elements", "image": f"{image_base}/boiler-sensors.png",
                       "elements": sensor_elements}),
        _desktop_only({"type": "heading", "heading": "Einspeisewert & Leistungsvorgabe am Zählerschrank",
                       "heading_style": "subtitle", "icon": "mdi:meter-electric"}),
        _desktop_only({"type": "picture-elements", "image": f"{image_base}/boiler-meter.png",
                       "elements": meter_elements}),
    ]

    sections = [{"type": "grid", "cards": status},
                {"type": "grid", "cards": history + functions},
                {"type": "grid", "cards": images}]
    if not MOBILE_SHOW_IMAGES:
        # Der Bilder-Abschnitt ist auf dem Smartphone komplett leer; eine leere
        # Section würde dort nur Abstand erzeugen.
        sections[2]["visibility"] = [
            {"condition": "screen", "media_query": f"(min-width: {MOBILE_MAX_WIDTH_PX + 1}px)"}
        ]
    return {"title": title, "path": slugify(title), "icon": "mdi:radiator",
            "type": "sections", "max_columns": 3, "sections": sections}


def build_dashboard(devices: list[dict], image_base: str) -> dict:
    """Komplette Lovelace-Konfiguration für alle Geräte."""
    views = []
    used_paths: set[str] = set()
    for device in devices:
        view = build_view(device, image_base)
        # Zwei Geräte mit gleichem Namen dürfen nicht denselben Pfad bekommen.
        path, n = view["path"], 2
        while path in used_paths:
            path = f"{view['path']}-{n}"
            n += 1
        view["path"] = path
        used_paths.add(path)
        views.append(view)
    return {"title": "ASKOHEAT+", "views": views}
