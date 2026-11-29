"""Konstanten für die ASKOHEAT+-Integration."""

from __future__ import annotations

from datetime import timedelta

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
# (oder der Dauer-Heartbeat aktiv ist, siehe CONF_HEARTBEAT). Deckt sich mit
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

# Options-Flow: Dauer-Heartbeat. Ist er an, sendet jede Number-Entity ihren
# zuletzt von HA gesetzten Wert auch bei 0 weiter (statt nur bei ungleich 0).
# Gedacht für den Betrieb mit Wizard "Home Assistant": HA ist dann der
# Energiemanager und muss dauerhaft senden, sonst schaltet das Gerät nach
# COMMUNICATION_TIMEOUT_HEATER_OFF (70s) ab. Standard aus, da 0 auf den
# gemeinsamen Registern Vorgaben anderer Regler überschreiben würde.
# Ab v0.13.0 standardmäßig an: Ist am Gerät der PTH-Wizard "Home Assistant"
# gewählt, ist HA der alleinige Energiemanager. Wer HA nur zum Beobachten
# nutzt, schaltet ihn mit dem Schalter "Dauer-Heartbeat" (Dashboard) aus.
# Gesendet wird ohnehin nur, nachdem HA selbst einen Wert gesetzt hat.
CONF_HEARTBEAT = "heartbeat"
HEARTBEAT_DEFAULT = True
