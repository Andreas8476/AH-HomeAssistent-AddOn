"""Schlanker REST-Client für die lokale JSON-API des ASKOHEAT+.

Das Gerät stellt eine Reihe unauthentifizierter ``GET``-Endpunkte unter
``http://<host>/<endpoint>`` bereit, die JSON liefern; Vorgabewerte werden
per ``PUT`` mit JSON auf ``/set`` geschrieben. Die vollständige
Endpunkt-Referenz, gegen die diese Integration gebaut wurde, steht in
``docs/de/02_api-referenz.md``.
"""

from __future__ import annotations

import json
import logging
import re
from typing import Any

import aiohttp

_LOGGER = logging.getLogger(__name__)

_NUMBER_RE = re.compile(r"-?\d+(?:[.,]\d+)?")

# Textwerte, die in den verschiedenen bool-artigen String-Feldern des Geräts
# "aus"/"inaktiv" bedeuten (z.B. "not active", "off", "disabled").
_INACTIVE_VALUES = {"not active", "off", "disabled", "false", "no", "0"}


class AskoheatApiError(Exception):
    """Wird ausgelöst, wenn das ASKOHEAT+-Gerät nicht erreichbar ist oder unerwartet antwortet."""


class AskoheatPutUnsupported(AskoheatApiError):
    """Das Gerät kennt PUT /set nicht (ältere Firmware)."""


def _format_value(value: float | int) -> str:
    """Wert als Text für JSON-Felder formatieren (ganze Zahlen ohne Nachkommastelle)."""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value)


class AskoheatApiClient:
    """Minimaler asynchroner Client für die lokale REST-API des ASKOHEAT+."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        host: str,
        port: int = 80,
    ) -> None:
        self._session = session
        self._host = host
        self._port = port
        # None = noch unbekannt; False, sobald das Gerät PUT /set mit 404/405
        # ablehnt (ältere Firmware) -> dann dauerhaft auf GET-Befehle ausweichen.
        self._put_supported: bool | None = None

    @property
    def base_url(self) -> str:
        """Die Basis-URL des Geräts liefern, z.B. http://192.168.20.54:80."""
        return f"http://{self._host}:{self._port}"

    async def async_get_endpoint(self, endpoint: str) -> dict[str, Any]:
        """Einen einzelnen JSON-Endpunkt vom Gerät abrufen.

        Löst bei jedem Verbindungs-, Timeout- oder Parsing-Problem einen
        AskoheatApiError aus, damit Aufrufer nur einen Exception-Typ
        behandeln müssen.
        """
        url = f"{self.base_url}/{endpoint}"
        try:
            async with self._session.get(url) as response:
                response.raise_for_status()
                # Das Gerät sendet nicht immer einen korrekten
                # JSON-Content-Type-Header, daher den Body von Hand parsen
                # statt sich darauf zu verlassen.
                text = await response.text()
        except TimeoutError as err:
            raise AskoheatApiError(f"Timeout requesting {url}") from err
        except (aiohttp.ClientError, RuntimeError) as err:
            # RuntimeError deckt "Session is closed" ab, das aiohttp auslöst
            # (kein ClientError), wenn während des Herunterfahrens/Neustarts
            # ein Request noch läuft, während HAs gemeinsame Session
            # geschlossen wird.
            raise AskoheatApiError(f"Error requesting {url}: {err}") from err

        try:
            data = json.loads(text)
        except ValueError as err:
            raise AskoheatApiError(f"Invalid JSON from {url}: {err}") from err

        if not isinstance(data, dict):
            raise AskoheatApiError(f"Unexpected JSON shape from {url}: {data!r}")

        return data

    async def async_get_home(self) -> dict[str, Any]:
        """gethome.json abrufen — der einzige regelmäßig gepollte Endpunkt."""
        return await self.async_get_endpoint("gethome.json")

    async def async_get_wizard(self) -> dict[str, Any]:
        """getwizard.json abrufen — vollständiger Konfigurations-Dump, selten/on demand."""
        return await self.async_get_endpoint("getwizard.json")

    async def async_get_wizard_status(self) -> dict[str, Any]:
        """getwizard_status.json abrufen — Verbindungsdiagnose, einmalig beim Start."""
        return await self.async_get_endpoint("getwizard_status.json")

    async def async_get_temperature_calibration(self) -> dict[str, Any]:
        """gettemperature_calibration.json abrufen, einmalig beim Start."""
        return await self.async_get_endpoint("gettemperature_calibration.json")

    async def async_get_registration(self) -> dict[str, Any]:
        """getreg.json abrufen — Installationsmetadaten, einmalig beim Start."""
        return await self.async_get_endpoint("getreg.json")

    @property
    def put_supported(self) -> bool | None:
        """Ob das Gerät PUT /set versteht (None = noch nicht ausprobiert)."""
        return self._put_supported

    async def async_set_input(
        self, field: str, command: str, value: float | int
    ) -> None:
        """Einen Vorgabewert setzen: bevorzugt per HTTP PUT JSON, sonst per GET.

        PUT mit JSON (``{"SET_HEATER_STEP": "5"}`` auf /set) wird vom Gerät als
        ``HTTP PUT JSON connected`` gezählt (TCP_CONNECTION), Textbefehle per
        GET nur als ``BROWSER CMD`` ohne "connected". Ältere Firmware ohne
        /set antwortet mit 404/405; dann wird einmalig auf den GET-Befehl
        ``command`` zurückgefallen und das für die Sitzung gemerkt.
        """
        if self._put_supported is not False:
            try:
                await self.async_put_json({field: _format_value(value)})
            except AskoheatPutUnsupported:
                _LOGGER.info(
                    "%s does not support PUT /set, falling back to GET commands",
                    self._host,
                )
                self._put_supported = False
            else:
                self._put_supported = True
                return
        await self.async_send_command(command, value)

    async def async_put_json(self, fields: dict[str, str]) -> None:
        """JSON-Felder per HTTP PUT auf /set setzen (``VERBOSE: off`` -> Antwort nur "OK").

        Löst AskoheatPutUnsupported aus, wenn das Gerät /set nicht kennt
        (404/405), sonst AskoheatApiError. Ein Wiederholungsversuch bei
        "Server disconnected" ist unbedenklich, da absolute Werte gesetzt werden.
        """
        url = f"{self.base_url}/set"
        body = {**fields, "VERBOSE": "off"}
        try:
            try:
                await self._async_put(url, body)
            except aiohttp.ServerDisconnectedError:
                _LOGGER.debug("Server disconnected on %s, retrying once", url)
                await self._async_put(url, body)
        except aiohttp.ClientResponseError as err:
            if err.status in (404, 405):
                raise AskoheatPutUnsupported(f"{url} -> HTTP {err.status}") from err
            raise AskoheatApiError(f"Error writing to {url}: {err}") from err
        except TimeoutError as err:
            raise AskoheatApiError(f"Timeout writing to {url}") from err
        except (aiohttp.ClientError, RuntimeError) as err:
            raise AskoheatApiError(f"Error writing to {url}: {err}") from err

    async def _async_put(self, url: str, body: dict[str, str]) -> None:
        """PUT mit JSON-Body senden; die Antwort (OK oder getcmd.json) wird verworfen."""
        async with self._session.put(url, json=body) as response:
            response.raise_for_status()
            await response.read()

    async def async_send_command(self, command: str, value: float | int) -> None:
        """Einen Schreib-Request ("Inline Command") senden, z.B. command="heater%20step".

        ``command`` muss bereits URL-kodiert sein (Leerzeichen als %20),
        passend zu den in docs/de/02_api-referenz.md dokumentierten Endpunkten.
        """
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        url = f"{self.base_url}/{command}?value={value}"
        try:
            async with self._session.get(url) as response:
                response.raise_for_status()
        except TimeoutError as err:
            raise AskoheatApiError(f"Timeout sending command to {url}") from err
        except (aiohttp.ClientError, RuntimeError) as err:
            raise AskoheatApiError(f"Error sending command to {url}: {err}") from err

    async def async_write_wizard(self, values: dict[str, str]) -> dict[str, Any]:
        """Installer-Einstellungen schreiben, z.B. values={"AUTO_REBOOT_HOUR": "3"}.

        POST auf /server1/ mit den geänderten Schlüsseln als JSON-Body (aus
        Jxfunc.js/Jbootloader.js der Geräte-Weboberfläche extended.html
        rekonstruiert). Live gegen das Testgerät verifiziert (mit Andreas'
        ausdrücklicher Freigabe): reines Merge der übergebenen Schlüssel, alle
        übrigen Werte bleiben unverändert; anders als die Inline-Commands
        oben verfallen diese Werte nicht nach 60s, kein Keep-Alive nötig. Die
        Antwort ist der vollständige, aktualisierte getwizard.json-Dump.
        """
        url = f"{self.base_url}/server1/"
        try:
            try:
                text = await self._async_post(url, values)
            except aiohttp.ServerDisconnectedError:
                # Der ESP32-Webserver schließt Keep-Alive-Verbindungen teils
                # stillschweigend; direkt nach einem GET (Read-Modify-Write
                # im Coordinator) erwischt der POST dann eine bereits tote,
                # wiederverwendete Verbindung (live am Testgerät beobachtet,
                # der Wert wurde dabei nicht geschrieben). Ein einmaliger
                # Wiederholungsversuch ist unbedenklich, da der POST absolute
                # Werte setzt (idempotent).
                _LOGGER.debug("Server disconnected on %s, retrying once", url)
                text = await self._async_post(url, values)
        except TimeoutError as err:
            raise AskoheatApiError(f"Timeout writing to {url}") from err
        except (aiohttp.ClientError, RuntimeError) as err:
            raise AskoheatApiError(f"Error writing to {url}: {err}") from err

        try:
            data = json.loads(text)
        except ValueError as err:
            raise AskoheatApiError(f"Invalid JSON from {url}: {err}") from err

        if not isinstance(data, dict):
            raise AskoheatApiError(f"Unexpected JSON shape from {url}: {data!r}")

        return data

    async def _async_post(self, url: str, values: dict[str, str]) -> str:
        """Einen JSON-POST senden und den Antwort-Body als Text liefern."""
        async with self._session.post(url, json=values) as response:
            response.raise_for_status()
            return await response.text()

    async def async_send_bare_command(self, path: str) -> None:
        """Einen parameterlosen Befehl senden, z.B. path="on" für den Notbetrieb.

        Anders als async_send_command nehmen diese Endpunkte kein ``?value=``
        entgegen und wirken wie ein physischer Tastendruck am Gerät (kein
        60s-Auto-Verfall).
        """
        url = f"{self.base_url}/{path}"
        try:
            async with self._session.get(url) as response:
                response.raise_for_status()
        except TimeoutError as err:
            raise AskoheatApiError(f"Timeout sending command to {url}") from err
        except (aiohttp.ClientError, RuntimeError) as err:
            raise AskoheatApiError(f"Error sending command to {url}: {err}") from err


def get_path(data: dict[str, Any], path: str) -> Any | None:
    """Einen gepunkteten Pfad (z.B. "ACTUAL_VALUES.ACTUAL_HEATER_STEP") in einem verschachtelten Dict nachschlagen."""
    current: Any = data
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def extract_number(value: Any) -> float | None:
    """Eine Fließkommazahl aus Werten wie "0 watts", "24 °C" oder reinen Zahlen extrahieren.

    Liefert None, wenn keine Zahl gefunden werden kann (z.B. leerer String,
    "not connected").
    """
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = _NUMBER_RE.search(str(value).replace(",", "."))
    if not match:
        return None
    try:
        return float(match.group().replace(",", "."))
    except ValueError:
        return None


def parse_active(value: Any) -> bool | None:
    """Geräteseitige "active"/"not active"-artige Strings in einen bool umwandeln.

    Liefert None, wenn der Wert leer/unbekannt ist, statt zu raten.
    """
    if value is None:
        return None
    text = str(value).strip().lower()
    if not text:
        return None
    return text not in _INACTIVE_VALUES
