"""ISS Tracker integration for Home Assistant."""
from __future__ import annotations

import logging
from datetime import timedelta

import aiohttp
import async_timeout

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

_LOGGER = logging.getLogger(__name__)

DOMAIN = "iss_tracker"
PLATFORMS = ["sensor"]

OPEN_NOTIFY_ASTROS = "http://api.open-notify.org/astros.json"
OPEN_NOTIFY_ISS = "http://api.open-notify.org/iss-now.json"
WHERE_THE_ISS = "https://api.wheretheiss.at/v1/satellites/25544"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up ISS Tracker from a config entry."""
    coordinator = ISSDataCoordinator(hass)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


class ISSDataCoordinator(DataUpdateCoordinator):
    """Coordinator to fetch ISS data from multiple APIs."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=30),
        )

    async def _async_update_data(self) -> dict:
        """Fetch data from APIs."""
        try:
            async with aiohttp.ClientSession() as session:
                # Fetch people in space
                async with async_timeout.timeout(10):
                    async with session.get(OPEN_NOTIFY_ASTROS) as resp:
                        astros_data = await resp.json()

                # Fetch detailed ISS telemetry
                async with async_timeout.timeout(10):
                    async with session.get(WHERE_THE_ISS) as resp:
                        iss_data = await resp.json()

                return {
                    "astros": astros_data,
                    "iss": iss_data,
                }
        except Exception as err:
            raise UpdateFailed(f"Error fetching ISS data: {err}") from err
