"""Konstanten für die ASKOHEAT+-Integration."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import timedelta
from typing import Any

DOMAIN = "askoheat_plus"
MANUFACTURER = "Askoma"

DEFAULT_PORT = 80
DEFAULT_SCAN_INTERVAL = 30  # Sekunden; die Geräte-Web-UI selbst pollt alle 2s.
MIN_SCAN_INTERVAL = 10
MAX_SCAN_INTERVAL = 300

CONF_SCAN_INTERVAL_DEFAULT = timedelta(seconds=DEFAULT_SCAN_INTERVAL)

# Primärer Polling-Endpunkt: ein einzelner Request pro Zyklus, bewusst auf nur
# diesen einen Endpunkt beschränkt, um den ESP32-Controller des Geräts nicht
# zu überlasten. Enthält bereits Geräteinfo, Live-Werte, gesetzte Eingaben
# und Status-Flags.
ENDPOINT_HOME = "gethome.json"

# Sekundär-Endpunkte: nur beim Start und per Button "Einstellungen neu laden"
# geladen (nicht im regulären Polling-Zyklus), siehe button.py.
ENDPOINT_WIZARD = "getwizard.json"
ENDPOINT_WIZARD_STATUS = "getwizard_status.json"
ENDPOINT_TEMPERATURE_CALIBRATION = "gettemperature_calibration.json"
ENDPOINT_REGISTRATION = "getreg.json"

# Pfad (innerhalb von gethome.json), der als unique_id des Config-Entry dient.
PATH_DEVICE_ID = "ASKOHEAT_PLUS_INFO.DEVICEID"

# Schreib-Endpunkte ("Inline Commands"), siehe docs/de/02_api-referenz.md.
# Über diese gesetzte Werte verfallen am Gerät nach ~60s, wenn sie nicht von
# einem Controller erneut gesendet werden — diese Integration implementiert
# dafür einen eingebauten Keep-Alive, siehe NUMBER_KEEPALIVE_INTERVAL unten.
CMD_HEATER_STEP = "heater%20step"
CMD_LOAD_SETPOINT = "load%20setpoint"
CMD_LOAD_FEEDIN = "load%20feedin"

# JSON-Felder für HTTP PUT auf /set (bevorzugter Schreibweg, das Gerät zeigt
# dann "HTTP PUT JSON connected"); die CMD_*-Textbefehle oben sind der
# Rückfall für ältere Firmware ohne /set.
JSON_HEATER_STEP = "SET_HEATER_STEP"
JSON_LOAD_SETPOINT = "LOAD_SETPOINT"
JSON_LOAD_FEEDIN = "LOAD_FEEDIN"

# Parameterlose Befehle (kein ?value=), wirken wie der physische Taster am
# Gerät — kein 60s-Auto-Verfall, daher hier kein Keep-Alive nötig.
CMD_EMERGENCY_ON = "on"
CMD_EMERGENCY_OFF = "off"
PATH_EMERGENCY_MODE = "STATUS_FLAGS.EMERGENCY_MODE"

PATH_NUMBER_OF_STEPS = "ASKOHEAT_PLUS_INFO.NUMBER_OF_STEPS"
PATH_MAX_POWER = "ASKOHEAT_PLUS_INFO.MAX_POWER"

# Fallback-Grenzwerte, nur verwendet wenn der dynamische Pfad oben nicht verfügbar ist.
FALLBACK_MAX_HEATER_STEP = 19  # dokumentiertes Maximum für Booster-Modelle
FALLBACK_MAX_LOAD_SETPOINT = 20000

# SET_LOAD_FEEDIN_INT16 im geräteeigenen JSON deutet auf int16-Speicherung hin.
LOAD_FEEDIN_MIN = -32768
LOAD_FEEDIN_MAX = 32767

# Das Gerät setzt einen geschriebenen Wert ~60s nach dem letzten Schreiben
# automatisch zurück, wenn ihn niemand erneut sendet. Number-Entities senden
# den letzten Wert in diesem Intervall erneut, solange er ungleich null ist
# (oder die Betriebsart "Energiemanager" aktiv ist, siehe CONF_CONTROL_MODE). Deckt sich mit
# dem herstellerseitig dokumentierten Verhalten, dass ein steuerndes Gerät
# genau das tun soll — anders als bei der Lese-Abfrage sind regelmäßige
# erneute Sendungen hier unbedenklich. 15s statt früher 45s, weil das Gerät
# "connected" (TCP_CONNECTION) nur 22s nach dem letzten JSON-Heizbefehl
# anzeigt; bei 45s stand die Anzeige zwischen zwei Sendungen auf "not connected".
NUMBER_KEEPALIVE_INTERVAL = 15

# Options-Flow-Schlüssel: optionale Quell-Entity, deren Zustand automatisch
# in die jeweilige Number-Entity übernommen wird (siehe link.py).
CONF_FEEDIN_SOURCE_ENTITY_ID = "feedin_source_entity_id"
CONF_SETPOINT_SOURCE_ENTITY_ID = "setpoint_source_entity_id"

# Betriebsart (Option des Config-Entry, Select "control_mode" im Dashboard und
# Options-Flow). Legt fest, wie weit Home Assistant das Gerät steuert:
#   monitoring      - HA liest nur. Schreiben der Vorgaben (Heizstufe,
#                     Leistungsvorgabe, Einspeisewert) und des Notbetriebs wird
#                     abgelehnt, Verknüpfungen ruhen, kein Keep-Alive. Ein
#                     anderer Regler (z.B. per Modbus) steuert ungestört.
#   manual          - HA sendet nur, was der Nutzer selbst setzt: Werte
#                     ungleich 0 werden per Keep-Alive gehalten (sonst
#                     verfallen sie nach 60s), 0 wird nicht weitergesendet.
#                     Verknüpfungen ruhen, nichts wird automatisch geändert.
#   energy_manager  - HA ist der alleinige Energiemanager (am Gerät PTH-Wizard
#                     "Home Assistant"): Verknüpfungen aktiv, der zuletzt
#                     gesetzte Wert wird auch bei 0 dauerhaft weitergesendet
#                     (Dauer-Heartbeat), sonst schaltet das Gerät nach
#                     COMMUNICATION_TIMEOUT_HEATER_OFF (70s) ab.
# Gesendet wird in allen Betriebsarten nur, nachdem HA selbst einen Wert
# gesetzt hat (bzw. die Verknüpfung beim Start synchronisiert).
CONF_CONTROL_MODE = "control_mode"
CONTROL_MODE_MONITORING = "monitoring"
CONTROL_MODE_MANUAL = "manual"
CONTROL_MODE_ENERGY_MANAGER = "energy_manager"
CONTROL_MODES = [
    CONTROL_MODE_MONITORING,
    CONTROL_MODE_MANUAL,
    CONTROL_MODE_ENERGY_MANAGER,
]
CONTROL_MODE_DEFAULT = CONTROL_MODE_ENERGY_MANAGER


def get_control_mode(options: Mapping[str, Any]) -> str:
    """Die Betriebsart aus den Optionen lesen (unbekannte Werte -> Standard)."""
    mode = options.get(CONF_CONTROL_MODE)
    return mode if mode in CONTROL_MODES else CONTROL_MODE_DEFAULT
