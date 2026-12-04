"""Number-Plattform für die ASKOHEAT+-Integration (Phase 2 — Steuern)."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.const import UnitOfPower, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.restore_state import ExtraStoredData, RestoreEntity
from homeassistant.util import dt as dt_util

from . import AskoheatConfigEntry
from .api import AskoheatApiError, extract_number, get_path
from .const import (
    CMD_HEATER_STEP,
    CMD_LOAD_FEEDIN,
    CMD_LOAD_SETPOINT,
    CONTROL_MODE_ENERGY_MANAGER,
    CONTROL_MODE_MONITORING,
    JSON_HEATER_STEP,
    JSON_LOAD_FEEDIN,
    JSON_LOAD_SETPOINT,
    FALLBACK_MAX_HEATER_STEP,
    FALLBACK_MAX_LOAD_SETPOINT,
    LOAD_FEEDIN_MAX,
    LOAD_FEEDIN_MIN,
    NUMBER_KEEPALIVE_INTERVAL,
    PATH_MAX_POWER,
    PATH_NUMBER_OF_STEPS,
    get_control_mode,
)
from .coordinator import AskoheatDataUpdateCoordinator
from .entity import AskoheatEntity

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, kw_only=True)
class AskoheatNumberEntityDescription(NumberEntityDescription):
    """Beschreibt ein ASKOHEAT+-Number-Steuerelement.

    ``json_field`` ist das Feld für HTTP PUT auf /set, ``command`` der bereits
    URL-kodierte GET-Befehl als Rückfall für ältere Firmware (siehe const.py).
    ``value_path`` liest den aktuellen Wert (zur Anzeige) aus gethome.json.
    ``max_value_path`` überschreibt, falls gesetzt, ``native_max_value``
    dynamisch mit einem bereits in gethome.json vorhandenen Wert
    (geräteseitig gemeldete Grenzwerte statt eines fest codierten Schätzwerts).
    """

    command: str
    json_field: str
    value_path: str
    max_value_path: str | None = None


NUMBER_DESCRIPTIONS: tuple[AskoheatNumberEntityDescription, ...] = (
    AskoheatNumberEntityDescription(
        key="heater_step_target",
        translation_key="heater_step_target",
        icon="mdi:radiator",
        native_min_value=0,
        native_max_value=FALLBACK_MAX_HEATER_STEP,
        native_step=1,
        command=CMD_HEATER_STEP,
        json_field=JSON_HEATER_STEP,
        value_path="SET_INPUTS.SET_HEATER_STEP",
        max_value_path=PATH_NUMBER_OF_STEPS,
    ),
    AskoheatNumberEntityDescription(
        key="load_setpoint",
        translation_key="load_setpoint",
        device_class=NumberDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        native_min_value=0,
        native_max_value=FALLBACK_MAX_LOAD_SETPOINT,
        native_step=50,
        mode=NumberMode.BOX,
        command=CMD_LOAD_SETPOINT,
        json_field=JSON_LOAD_SETPOINT,
        value_path="SET_INPUTS.SET_LOAD_SETPOINT",
        max_value_path=PATH_MAX_POWER,
    ),
    AskoheatNumberEntityDescription(
        key="load_feedin",
        translation_key="load_feedin",
        device_class=NumberDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        native_min_value=LOAD_FEEDIN_MIN,
        native_max_value=LOAD_FEEDIN_MAX,
        native_step=10,
        mode=NumberMode.BOX,
        command=CMD_LOAD_FEEDIN,
        json_field=JSON_LOAD_FEEDIN,
        value_path="SET_INPUTS.SET_LOAD_FEEDIN",
    ),
)


# Number, deren Wert als Rückfall-Heartbeat gesendet wird, wenn HA im
# Energiemanager-Modus startet und noch keinen Wert kennt (siehe
# async_ensure_energy_manager_heartbeat).
HEARTBEAT_FALLBACK_KEY = "heater_step_target"


@dataclass
class AskoheatNumberExtraStoredData(ExtraStoredData):
    """Zuletzt von HA gesetzter Wert, über Neustarts/Neuladen hinweg gemerkt."""

    last_set_value: float | None

    def as_dict(self) -> dict[str, Any]:
        return {"last_set_value": self.last_set_value}


class AskoheatNumber(AskoheatEntity, NumberEntity, RestoreEntity):
    """Ein setzbarer ASKOHEAT+-Wert, geschrieben per HTTP PUT JSON (Rückfall: Inline-Command).

    Das Gerät setzt diese Werte von sich aus ~60s nach dem letzten Schreiben
    zurück, wenn sie niemand erneut sendet (herstellerseitig dokumentiertes
    Verhalten — ein steuerndes Gerät soll kontinuierlich weitersenden). Diese
    Entity sendet den zuletzt gesetzten Wert alle NUMBER_KEEPALIVE_INTERVAL
    Sekunden erneut, solange er ungleich null ist, und stoppt, sobald er auf 0
    gesetzt wird (oder die Entity entfernt wird) — außer der Dauer-Heartbeat
    (Betriebsart "Energiemanager") wird auch 0 weitergesendet; im Monitoring wird
    gar nicht geschrieben. Siehe docs/de/02_api-referenz.md.
    """

    entity_description: AskoheatNumberEntityDescription

    def __init__(
        self,
        coordinator: AskoheatDataUpdateCoordinator,
        description: AskoheatNumberEntityDescription,
    ) -> None:
        super().__init__(coordinator, description)
        self._last_set_value: float | None = None
        self._unsub_keepalive: Callable[[], None] | None = None

    @property
    def extra_restore_state_data(self) -> AskoheatNumberExtraStoredData:
        return AskoheatNumberExtraStoredData(self._last_set_value)

    @property
    def heartbeat_active(self) -> bool:
        return self._unsub_keepalive is not None

    async def async_added_to_hass(self) -> None:
        """Registrieren und im Energiemanager-Modus den Heartbeat fortsetzen.

        Ohne das ging der Heartbeat bei jedem Neustart und jedem Neuladen des
        Eintrags (z.B. Wechsel der Betriebsart) verloren: _last_set_value lebt
        nur im Speicher, und ohne verknüpfte Quelle setzt danach niemand einen
        Wert -> Gerät "HTTP PUT JSON not connected", Heizung aus nach 70 s.
        """
        await super().async_added_to_hass()
        self.coordinator.control_numbers[self.entity_description.key] = self
        if self._control_mode() != CONTROL_MODE_ENERGY_MANAGER:
            return
        extra = await self.async_get_last_extra_data()
        value = extract_number(extra.as_dict().get("last_set_value")) if extra else None
        if value is not None:
            await self.async_resume_heartbeat(value)

    async def async_resume_heartbeat(self, value: float) -> None:
        """Wert übernehmen, sofort senden und den Keep-Alive starten (ohne Fehler zu werfen)."""
        self._last_set_value = value
        self.async_write_ha_state()
        _LOGGER.info(
            "Energiemanager: Heartbeat für %s mit Wert %s aufgenommen",
            self.entity_description.key,
            value,
        )
        self._start_keepalive()
        await self._async_keepalive_tick(dt_util.utcnow())

    @property
    def native_value(self) -> Any:
        # Den Wert, den wir gerade aktiv am Leben halten, gegenüber dem
        # nächsten SET_INPUTS.*-Snapshot bevorzugen — sofortiges UI-Feedback,
        # und korrekt solange ein Keep-Alive läuft, da wir selbst den Wert dort halten.
        if self._last_set_value is not None:
            return self._last_set_value
        if self.coordinator.data is None:
            return None
        return extract_number(get_path(self.coordinator.data, self.entity_description.value_path))

    @property
    def native_max_value(self) -> float:
        max_path = self.entity_description.max_value_path
        if max_path and self.coordinator.data:
            dynamic_max = extract_number(get_path(self.coordinator.data, max_path))
            if dynamic_max is not None:
                return dynamic_max
        return self.entity_description.native_max_value

    async def async_set_native_value(self, value: float) -> None:
        if self._control_mode() == CONTROL_MODE_MONITORING:
            raise HomeAssistantError(
                "Betriebsart ist Monitoring: Home Assistant schreibt keine Vorgaben "
                "an den ASKOHEAT+. Betriebsart auf Manuell oder Energiemanager stellen."
            )
        await self._async_send(value)
        self._last_set_value = value
        self.async_write_ha_state()
        if self._keepalive_wanted():
            self._start_keepalive()
        else:
            self._stop_keepalive()
        await self.coordinator.async_request_refresh()

    async def _async_send(self, value: float) -> None:
        try:
            await self.coordinator.client.async_set_input(
                self.entity_description.json_field,
                self.entity_description.command,
                value,
            )
        except AskoheatApiError as err:
            raise HomeAssistantError(
                f"Could not set {self.entity_description.key} on ASKOHEAT+: {err}"
            ) from err

    def _control_mode(self) -> str:
        return get_control_mode(self.coordinator.config_entry.options)

    def _keepalive_wanted(self) -> bool:
        """Ob der zuletzt gesetzte Wert weitergesendet werden soll.

        Nie im Monitoring; sonst immer bei Wert ungleich 0; bei 0 nur als
        Energiemanager (Dauer-Heartbeat), sofern HA überhaupt schon einen Wert
        gesetzt hat.
        """
        mode = self._control_mode()
        if mode == CONTROL_MODE_MONITORING or self._last_set_value is None:
            return False
        if self._last_set_value:
            return True
        return mode == CONTROL_MODE_ENERGY_MANAGER

    def _start_keepalive(self) -> None:
        self._stop_keepalive()
        self._unsub_keepalive = async_track_time_interval(
            self.hass, self._async_keepalive_tick, timedelta(seconds=NUMBER_KEEPALIVE_INTERVAL)
        )

    def _stop_keepalive(self) -> None:
        if self._unsub_keepalive is not None:
            self._unsub_keepalive()
            self._unsub_keepalive = None

    async def _async_keepalive_tick(self, _now: datetime) -> None:
        if not self._keepalive_wanted():
            self._stop_keepalive()
            return
        try:
            await self.coordinator.client.async_set_input(
                self.entity_description.json_field,
                self.entity_description.command,
                self._last_set_value,
            )
        except AskoheatApiError as err:
            _LOGGER.warning(
                "Keep-alive resend failed for %s: %s", self.entity_description.key, err
            )

    async def async_will_remove_from_hass(self) -> None:
        self._stop_keepalive()
        if self.coordinator.control_numbers.get(self.entity_description.key) is self:
            del self.coordinator.control_numbers[self.entity_description.key]
        await super().async_will_remove_from_hass()


async def async_ensure_energy_manager_heartbeat(
    coordinator: AskoheatDataUpdateCoordinator,
) -> None:
    """Im Energiemanager-Modus sicherstellen, dass mindestens ein Heartbeat läuft.

    Aufgerufen nach dem Setup der Plattformen und Verknüpfungen. Läuft danach
    noch kein Keep-Alive (kein gemerkter Wert, keine Quelle), wird die
    Heizstufe mit dem aktuell am Gerät gültigen Wert (sonst 0) gesendet. Das
    entspricht dem, was das Gerät ohnehin tun würde (Heizung aus), hält aber
    die Verbindung, statt nach 70 s in den Kommunikations-Timeout zu laufen.
    """
    if get_control_mode(coordinator.config_entry.options) != CONTROL_MODE_ENERGY_MANAGER:
        return
    numbers = coordinator.control_numbers
    if any(number.heartbeat_active for number in numbers.values()):
        return
    fallback = numbers.get(HEARTBEAT_FALLBACK_KEY)
    if fallback is None:
        return
    current = None
    if coordinator.data:
        current = extract_number(
            get_path(coordinator.data, fallback.entity_description.value_path)
        )
    await fallback.async_resume_heartbeat(current or 0)


@dataclass(frozen=True, kw_only=True)
class AskoheatWizardNumberEntityDescription(NumberEntityDescription):
    """Beschreibt eine schreibbare Installer-Einstellung aus getwizard.json.

    Anders als AskoheatNumberEntityDescription: liest/schreibt direkt einen
    flachen Schlüssel aus getwizard.json über den POST-Endpunkt server1/
    (siehe api.py, async_write_wizard) statt einen Inline-Command mit
    ?value=. Live gegen das Testgerät verifiziert: diese Werte verfallen
    nicht nach 60s, also kein Keep-Alive nötig (anders als bei
    AskoheatNumber oben).
    """

    wizard_key: str
    max_value_path: str | None = None


WIZARD_NUMBER_DESCRIPTIONS: tuple[AskoheatWizardNumberEntityDescription, ...] = (
    AskoheatWizardNumberEntityDescription(
        key="legio_target_temperature_set",
        translation_key="legio_target_temperature_set",
        icon="mdi:bacteria-outline",
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        native_min_value=20,
        native_max_value=95,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_LEGIO_TEMPERATURE",
    ),
    AskoheatWizardNumberEntityDescription(
        key="low_tariff_target_temperature_set",
        translation_key="low_tariff_target_temperature_set",
        icon="mdi:cash-clock",
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        native_min_value=20,
        native_max_value=95,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_TEMPERATURE_LOW_TARIFF",
    ),
    AskoheatWizardNumberEntityDescription(
        key="heat_pump_request_on_step_set",
        translation_key="heat_pump_request_on_step_set",
        icon="mdi:heat-pump",
        native_min_value=0,
        native_max_value=FALLBACK_MAX_HEATER_STEP,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_HEAT_PUMP_REQUEST_ON_STEP",
        max_value_path=PATH_NUMBER_OF_STEPS,
    ),
    AskoheatWizardNumberEntityDescription(
        key="heat_pump_request_off_step_set",
        translation_key="heat_pump_request_off_step_set",
        icon="mdi:heat-pump-outline",
        native_min_value=0,
        native_max_value=FALLBACK_MAX_HEATER_STEP,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_HEAT_PUMP_REQUEST_OFF_STEP",
        max_value_path=PATH_NUMBER_OF_STEPS,
    ),
    AskoheatWizardNumberEntityDescription(
        key="heat_pump_request_target_temperature_set",
        translation_key="heat_pump_request_target_temperature_set",
        icon="mdi:heat-pump",
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        native_min_value=20,
        native_max_value=95,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_TEMPERATURE_HEAT_PUMP_REQUEST",
    ),
    AskoheatWizardNumberEntityDescription(
        key="legio_heatup_limit_set",
        translation_key="legio_heatup_limit_set",
        icon="mdi:timer-sand",
        native_unit_of_measurement=UnitOfTime.MINUTES,
        native_min_value=0,
        native_max_value=1440,
        native_step=10,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_LEGIO_HEATUP_MINUTES",
    ),
    # --- Temperatur-Funktionen (Geräte-Weboberfläche: "Temperatur
    # Funktionen"), zugehörige "Aktiviert"-Schalter in switch.py.
    AskoheatWizardNumberEntityDescription(
        key="minimum_temperature_set",
        translation_key="minimum_temperature_set",
        icon="mdi:thermometer-low",
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        native_min_value=0,
        native_max_value=95,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_TEMPERATURE_MINIMUM",
    ),
    # Achtung: Das Gerät kennt nur EIN Register für "Temperatur bei
    # Einspeisewert" und "Temperatur bei Leistungsvorgabe" — die
    # Geräte-Weboberfläche bindet beide Eingabefelder an
    # MODBUS_CON_TEMPERATURE_LOAD_SETPOINT (Jextended.js), es gibt kein
    # eigenes Feedin-Temperatur-Register. Daher hier bewusst nur eine Entity.
    AskoheatWizardNumberEntityDescription(
        key="load_temperature_set",
        translation_key="load_temperature_set",
        icon="mdi:solar-power-variant",
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        native_min_value=20,
        native_max_value=95,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_TEMPERATURE_LOAD_SETPOINT",
    ),
    AskoheatWizardNumberEntityDescription(
        key="heater_step_temperature_set",
        translation_key="heater_step_temperature_set",
        icon="mdi:radiator",
        device_class=NumberDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        native_min_value=20,
        native_max_value=95,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_TEMPERATURE_SET_HEATER_STEP",
    ),
    AskoheatWizardNumberEntityDescription(
        key="auto_heater_off_timeout_set",
        translation_key="auto_heater_off_timeout_set",
        icon="mdi:timer-off-outline",
        native_unit_of_measurement=UnitOfTime.MINUTES,
        native_min_value=0,
        native_max_value=1440,
        native_step=10,
        mode=NumberMode.BOX,
        entity_category=EntityCategory.CONFIG,
        wizard_key="MODBUS_CON_AUTO_HEATER_OFF_MINUTES",
    ),
)


class AskoheatWizardNumber(AskoheatEntity, NumberEntity):
    """Eine schreibbare Installer-Einstellung aus getwizard.json.

    Liest/schreibt coordinator.secondary.wizard direkt (Sekundär-Endpunkt,
    nur einmalig beim Start automatisch abgefragt) — nach einem Schreiben
    wird der lokale Cache sofort mit aktualisiert, damit die UI ohne
    Wartezeit auf den nächsten Poll den neuen Wert zeigt.
    """

    entity_description: AskoheatWizardNumberEntityDescription

    @property
    def native_value(self) -> Any:
        return extract_number(
            self.coordinator.secondary.wizard.get(self.entity_description.wizard_key)
        )

    @property
    def native_max_value(self) -> float:
        max_path = self.entity_description.max_value_path
        if max_path and self.coordinator.data:
            dynamic_max = extract_number(get_path(self.coordinator.data, max_path))
            if dynamic_max is not None:
                return dynamic_max
        return self.entity_description.native_max_value

    async def async_set_native_value(self, value: float) -> None:
        wizard_key = self.entity_description.wizard_key
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        try:
            updated = await self.coordinator.client.async_write_wizard(
                {wizard_key: str(value)}
            )
        except AskoheatApiError as err:
            raise HomeAssistantError(
                f"Could not set {self.entity_description.key} on ASKOHEAT+: {err}"
            ) from err
        self.coordinator.secondary.wizard = updated
        self.async_write_ha_state()


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AskoheatConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """ASKOHEAT+-Number-Entities aus einem Config-Entry einrichten."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            *(AskoheatNumber(coordinator, description) for description in NUMBER_DESCRIPTIONS),
            *(
                AskoheatWizardNumber(coordinator, description)
                for description in WIZARD_NUMBER_DESCRIPTIONS
            ),
        ]
    )
