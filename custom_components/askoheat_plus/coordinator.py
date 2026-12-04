"""Update-Coordinator für die ASKOHEAT+-Integration."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import AskoheatApiClient, AskoheatApiError, get_path
from .const import DOMAIN, MANUFACTURER, PATH_DEVICE_ID

_LOGGER = logging.getLogger(__name__)


@dataclass
class AskoheatSecondaryData:
    """Daten der selten abgefragten Sekundär-Endpunkte, beim Start und auf Anforderung geladen."""

    wizard_status: dict[str, Any] = field(default_factory=dict)
    temperature_calibration: dict[str, Any] = field(default_factory=dict)
    registration: dict[str, Any] = field(default_factory=dict)
    wizard: dict[str, Any] = field(default_factory=dict)


class AskoheatDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator, der gethome.json in regelmäßigem Intervall abfragt.

    Nur gethome.json wird wiederholt abgefragt, bewusst so entworfen (siehe
    docs/de/02_api-referenz.md, "Abfrage-Strategie"), um den ESP32-Controller
    des Geräts nicht zu überlasten. Die übrigen, weniger zeitkritischen
    Endpunkte werden nach dem ersten erfolgreichen Update und danach nur auf
    Anforderung (async_reload_secondary, Button) geladen.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        client: AskoheatApiClient,
        scan_interval: int,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.client = client
        self.secondary = AskoheatSecondaryData()
        # Steuer-Number-Entities (number.py) nach Key, für den Energiemanager-
        # Heartbeat beim Start (async_ensure_energy_manager_heartbeat).
        self.control_numbers: dict[str, Any] = {}
        self._secondary_fetched = False
        # Zeitpunkt des letzten erfolgreichen Polls, für die "Herzschlag"-
        # Anzeige im Dashboard. last_updated von normalen Sensoren eignet sich
        # dafür nicht: Home Assistant aktualisiert last_updated nur, wenn sich
        # der Wert selbst ändert, nicht bei jedem Poll (z.B. bei konstanter
        # Heizleistung stand hier sonst ein veralteter Zeitstempel).
        self.last_update_time: datetime | None = None

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            data = await self.client.async_get_home()
        except AskoheatApiError as err:
            raise UpdateFailed(f"Error communicating with ASKOHEAT+: {err}") from err

        self.last_update_time = dt_util.utcnow()

        if not self._secondary_fetched:
            # Vor dem Abruf schon als erledigt markieren: ein Fehlschlag hier
            # darf bei jedem weiteren Poll keinen Retry-Sturm gegen das Gerät auslösen.
            self._secondary_fetched = True
            await self._async_fetch_secondary()

        return data

    async def async_reload_secondary(self) -> None:
        """Die Sekundär-Endpunkte auf Anforderung neu laden (Button "Einstellungen neu laden").

        Bewusst kein automatisches Intervall, sondern nur manuell ausgelöst
        (Andreas' Wunsch), damit das Gerät nicht zusätzlich belastet wird.
        Nützlich z.B. nachdem Einstellungen direkt in der Geräte-Weboberfläche
        geändert wurden.
        """
        await self._async_fetch_secondary()
        self.async_update_listeners()

    async def async_write_wizard_flags(self, wizard_key: str, mask: int, bits: int) -> None:
        """Einzelne Bits eines Bitfeld-Registers aus getwizard.json setzen.

        Mehrere Funktionen teilen sich ein Register (z.B.
        MODBUS_CON_INPUT_SETTING für die "Aktiviert"-Checkboxen), daher
        Read-Modify-Write: vorher getwizard.json frisch laden, damit
        zwischenzeitlich in der Geräte-Weboberfläche geänderte Bits nicht mit
        einem veralteten Cache-Stand überschrieben werden. Nur die Bits in
        ``mask`` werden durch ``bits`` ersetzt, alle übrigen bleiben erhalten
        (genau wie setupGroupChangeHandler in der Geräte-Weboberfläche).
        """
        wizard = await self.client.async_get_wizard()
        try:
            current = int(wizard[wizard_key])
        except (KeyError, TypeError, ValueError) as err:
            raise AskoheatApiError(f"Register {wizard_key} not readable: {err}") from err
        new_value = (current & ~mask) | (bits & mask)
        if new_value == current:
            self.secondary.wizard = wizard
        else:
            self.secondary.wizard = await self.client.async_write_wizard(
                {wizard_key: str(new_value)}
            )
        self.async_update_listeners()

    async def _async_fetch_secondary(self) -> None:
        """Die selten abgefragten Sekundär-Endpunkte laden (beim Start und auf Anforderung)."""
        fetchers = (
            ("wizard_status", self.client.async_get_wizard_status),
            ("temperature_calibration", self.client.async_get_temperature_calibration),
            ("registration", self.client.async_get_registration),
            # Installer-Einstellungen (Temperatur-Funktionen, Legionellenschutz,
            # Niedertarif, Einspeise-Zeitfenster, Wärmepumpen-Anforderung,
            # Timeouts, ...), siehe number.py/time.py/switch.py/select.py.
            # Wie die anderen Sekundär-Endpunkte nur beim Start und per
            # Button "Einstellungen neu laden" geladen, nicht live.
            ("wizard", self.client.async_get_wizard),
        )
        for key, fetch in fetchers:
            try:
                setattr(self.secondary, key, await fetch())
            except AskoheatApiError as err:
                _LOGGER.warning("Could not fetch secondary endpoint %s: %s", key, err)

    @property
    def device_id(self) -> str | None:
        """Die MAC-artige DEVICEID des Geräts liefern, verwendet als unique_id."""
        return get_path(self.data, PATH_DEVICE_ID) if self.data else None

    @property
    def device_info(self) -> DeviceInfo:
        """DeviceInfo aus dem ASKOHEAT_PLUS_INFO-Block von gethome.json aufbauen."""
        info = get_path(self.data, "ASKOHEAT_PLUS_INFO") or {}
        device_id = self.device_id or self.config_entry.entry_id
        article_name = info.get("ARTICLE_NAME")
        return DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            manufacturer=MANUFACTURER,
            name=article_name or "ASKOHEAT+",
            model=article_name,
            hw_version=info.get("HARDWARE_VERSION"),
            sw_version=info.get("SOFTWARE_VERSION"),
            serial_number=info.get("SERIAL_NUMBER"),
            configuration_url=f"{self.client.base_url}/",
        )
