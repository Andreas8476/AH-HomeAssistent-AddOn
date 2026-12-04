"""Die ASKOHEAT+-Integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AskoheatApiClient
from .const import DEFAULT_PORT, DEFAULT_SCAN_INTERVAL
from .coordinator import AskoheatDataUpdateCoordinator
from .dashboard import (
    async_refresh_dashboard,
    async_remove_dashboard_if_unused,
    async_setup_dashboard,
)
from .link import async_setup_links

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.NUMBER,
    Platform.SWITCH,
    Platform.TIME,
    Platform.SELECT,
    Platform.BUTTON,
]

type AskoheatConfigEntry = ConfigEntry[AskoheatDataUpdateCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: AskoheatConfigEntry) -> bool:
    """ASKOHEAT+ aus einem Config-Entry einrichten."""
    host = entry.data[CONF_HOST]
    port = entry.data.get(CONF_PORT, DEFAULT_PORT)
    scan_interval = entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)

    session = async_get_clientsession(hass)
    client = AskoheatApiClient(session, host, port)
    coordinator = AskoheatDataUpdateCoordinator(hass, entry, client, scan_interval)

    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    await async_setup_links(hass, entry, coordinator)
    # Energiemanager: Heartbeat nach Neustart/Neuladen sofort wieder aufnehmen.
    # Lokaler Import: number.py importiert AskoheatConfigEntry aus diesem Modul.
    from .number import async_ensure_energy_manager_heartbeat  # noqa: PLC0415

    await async_ensure_energy_manager_heartbeat(coordinator)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    # Dashboard "ASKOHEAT+" in der Seitenleiste (seit v0.16.0 von der
    # Integration selbst bereitgestellt, siehe dashboard.py).
    await async_setup_dashboard(hass)

    return True


async def _async_update_listener(hass: HomeAssistant, entry: AskoheatConfigEntry) -> None:
    """Bei Options-Änderungen (z.B. neue/entfernte Entity-Verknüpfung) neu laden."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: AskoheatConfigEntry) -> bool:
    """Einen ASKOHEAT+-Config-Entry entladen."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        async_refresh_dashboard(hass)
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: AskoheatConfigEntry) -> None:
    """Gerät gelöscht: Dashboard entfernen, falls es das letzte war."""
    async_remove_dashboard_if_unused(hass, entry.entry_id)
