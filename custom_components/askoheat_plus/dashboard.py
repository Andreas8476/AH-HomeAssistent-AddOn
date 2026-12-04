"""Das ASKOHEAT+-Dashboard: wird von der Integration selbst bereitgestellt.

Bis v0.15.x musste das Dashboard per Skript (dashboard/generate_dashboard.py)
erzeugt, in configuration.yaml eingetragen und die Bilder von Hand nach www/
kopiert werden. Der Marketplace (HACS) installiert aber nur diesen Ordner,
deshalb fehlte das Dashboard bei Neuinstallationen komplett.

Jetzt:
- Die Bilder liegen in images/ und werden unter STATIC_URL ausgeliefert.
- Das Dashboard "ASKOHEAT+" (URL /askoheat-plus) wird als Lovelace-Panel
  registriert. Seine Konfiguration wird bei jedem Abruf aus der Entity-
  Registry gebaut (dashboard_views.py), passt also immer zu den aktuell
  eingerichteten Geräten.
- Ändern sich Entities (Gerät hinzugefügt, umbenannt, Bereich geändert),
  wird das Frontend über EVENT_LOVELACE_UPDATED benachrichtigt.

Hinweis: Das Einhängen nutzt interne Strukturen der Lovelace-Integration
(LovelaceData.dashboards, LovelaceConfig). Schlägt das nach einem HA-Update
fehl, wird nur eine Warnung protokolliert; die Integration selbst läuft
weiter.
"""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.const import (
    LOVELACE_DATA,
    MODE_YAML,
    ConfigNotFound,
)
from homeassistant.components.lovelace.dashboard import LovelaceConfig
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.json import json_bytes, json_fragment

from .const import DOMAIN
from .dashboard_views import build_dashboard

_LOGGER = logging.getLogger(__name__)

URL_PATH = "askoheat-plus"
TITLE = "ASKOHEAT+"
ICON = "mdi:radiator"
STATIC_URL = "/askoheat_plus_static"
IMAGES_DIR = Path(__file__).parent / "images"

DATA_DASHBOARD = f"{DOMAIN}_dashboard"
DATA_STATIC_REGISTERED = f"{DOMAIN}_static_registered"
DATA_LOCK = f"{DOMAIN}_dashboard_lock"


def _collect_devices(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Ein Dict pro aktivem ASKOHEAT+-Config-Entry (Titel, Host, Entities)."""
    registry = er.async_get(hass)
    devices = []
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.disabled_by is not None:
            continue
        entities: dict[str, str] = {}
        for ent in er.async_entries_for_config_entry(registry, entry.entry_id):
            # unique_id = f"{device_id}_{key}" (entity.py); die device_id
            # enthält keine Unterstriche.
            if ent.disabled_by is not None or "_" not in (ent.unique_id or ""):
                continue
            entities[ent.unique_id.split("_", 1)[1]] = ent.entity_id
        devices.append(
            {
                "title": entry.title or TITLE,
                "host": entry.data.get("host"),
                "entities": entities,
            }
        )
    return devices


class AskoheatDashboard(LovelaceConfig):
    """Lovelace-Dashboard, dessen Konfiguration live erzeugt wird.

    Modus "yaml": Das Frontend zeigt es als nicht im UI bearbeitbar an —
    gewollt, da es bei jeder Geräteänderung neu erzeugt wird. Wer es anpassen
    möchte, kopiert es über "Rohdaten-Konfigurationseditor" eines eigenen
    Dashboards (siehe docs/de/11_dashboard.md).
    """

    def __init__(self, hass: HomeAssistant) -> None:
        super().__init__(
            hass,
            URL_PATH,
            {
                "mode": MODE_YAML,
                "title": TITLE,
                "icon": ICON,
                "show_in_sidebar": True,
                "require_admin": False,
            },
        )
        self._last_json: bytes | None = None

    @property
    def mode(self) -> str:
        return MODE_YAML

    def _build(self) -> dict[str, Any]:
        devices = _collect_devices(self.hass)
        if not devices:
            raise ConfigNotFound
        return build_dashboard(devices, STATIC_URL)

    async def async_get_info(self) -> dict[str, Any]:
        try:
            config = self._build()
        except ConfigNotFound:
            return {"mode": self.mode, "error": "Kein ASKOHEAT+-Gerät eingerichtet"}
        return {"mode": self.mode, "views": len(config["views"])}

    async def async_load(self, force: bool) -> dict[str, Any]:
        return self._build()

    async def async_json(self, force: bool) -> json_fragment:
        data = json_bytes(self._build())
        self._last_json = data
        return json_fragment(data)

    @callback
    def async_check_changed(self) -> None:
        """Frontend benachrichtigen, falls sich die erzeugte Konfiguration geändert hat."""
        try:
            data = json_bytes(self._build())
        except ConfigNotFound:
            data = b""
        if self._last_json is not None and data != self._last_json:
            self._last_json = data
            self._config_updated()


async def async_setup_dashboard(hass: HomeAssistant) -> None:
    """Dashboard und Bilder bereitstellen (idempotent, bei jedem Entry-Setup aufgerufen).

    Mehrere Geräte werden beim Start parallel eingerichtet; die Sperre
    verhindert, dass das zweite das gerade vom ersten angelegte Dashboard für
    ein fremdes hält.
    """
    lock: asyncio.Lock = hass.data.setdefault(DATA_LOCK, asyncio.Lock())
    async with lock:
        await _async_setup_dashboard_locked(hass)


async def _async_setup_dashboard_locked(hass: HomeAssistant) -> None:
    if (existing := hass.data.get(DATA_DASHBOARD)) is not None:
        existing["dashboard"].async_check_changed()
        return

    if not hass.data.get(DATA_STATIC_REGISTERED):
        # Statische Pfade lassen sich nicht wieder abmelden, daher nur einmal
        # pro HA-Laufzeit registrieren.
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(IMAGES_DIR), cache_headers=False)]
        )
        hass.data[DATA_STATIC_REGISTERED] = True

    try:
        lovelace_data = hass.data[LOVELACE_DATA]
        if URL_PATH in lovelace_data.dashboards or frontend.async_panel_exists(hass, URL_PATH):
            _LOGGER.warning(
                "Unter /%s ist bereits ein anderes Dashboard eingetragen (z. B. der "
                "alte 'lovelace: dashboards: askoheat-plus:'-Block in configuration.yaml "
                "aus v0.15.x). Das von der Integration bereitgestellte ASKOHEAT+-Dashboard "
                "wird deshalb nicht angelegt. Den alten Eintrag entfernen und Home "
                "Assistant neu starten.",
                URL_PATH,
            )
            return

        dashboard = AskoheatDashboard(hass)
        lovelace_data.dashboards[URL_PATH] = dashboard
        frontend.async_register_built_in_panel(
            hass,
            "lovelace",
            sidebar_title=TITLE,
            sidebar_icon=ICON,
            frontend_url_path=URL_PATH,
            config={"mode": MODE_YAML},
            require_admin=False,
            show_in_sidebar=True,
        )
    except Exception:  # noqa: BLE001 - interne Lovelace-API, darf die Integration nie blockieren
        _LOGGER.warning(
            "ASKOHEAT+-Dashboard konnte nicht angelegt werden (geänderte interne "
            "Lovelace-API?). Die Integration funktioniert trotzdem.",
            exc_info=True,
        )
        return

    debouncer = Debouncer(
        hass,
        _LOGGER,
        cooldown=2,
        immediate=False,
        function=dashboard.async_check_changed,
    )

    @callback
    def _registry_updated(event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        debouncer.async_schedule_call()

    unsub = hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, _registry_updated)
    hass.data[DATA_DASHBOARD] = {"dashboard": dashboard, "unsub": unsub, "debouncer": debouncer}
    _LOGGER.debug("ASKOHEAT+-Dashboard unter /%s angelegt", URL_PATH)


@callback
def async_refresh_dashboard(hass: HomeAssistant) -> None:
    """Nach Entladen/Entfernen eines Geräts die Ansichten aktualisieren."""
    if (existing := hass.data.get(DATA_DASHBOARD)) is not None:
        existing["dashboard"].async_check_changed()


@callback
def async_remove_dashboard_if_unused(hass: HomeAssistant, removed_entry_id: str) -> None:
    """Dashboard entfernen, wenn kein ASKOHEAT+-Gerät mehr eingerichtet ist."""
    remaining = [
        e
        for e in hass.config_entries.async_entries(DOMAIN)
        if e.entry_id != removed_entry_id
    ]
    if remaining:
        async_refresh_dashboard(hass)
        return
    if (existing := hass.data.pop(DATA_DASHBOARD, None)) is None:
        return
    existing["unsub"]()
    existing["debouncer"].async_shutdown()
    try:
        hass.data[LOVELACE_DATA].dashboards.pop(URL_PATH, None)
        frontend.async_remove_panel(hass, URL_PATH, warn_if_unknown=False)
    except Exception:  # noqa: BLE001
        _LOGGER.debug("Entfernen des ASKOHEAT+-Dashboards fehlgeschlagen", exc_info=True)
