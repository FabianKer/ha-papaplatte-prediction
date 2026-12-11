"""Data update coordinators for the Kommt Kevin Online? integration."""

from dataclasses import dataclass
from datetime import timedelta
import logging
from typing import override

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import PapaplatteApi, Predictions
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

PREDICTIONS_UPDATE_INTERVAL = timedelta(minutes=5)
LIVE_STATUS_UPDATE_INTERVAL = timedelta(seconds=30)


@dataclass
class PapaplatteRuntimeData:
    """Runtime data shared by the platforms of a config entry."""

    predictions: PapaplattePredictionsCoordinator
    live_status: PapaplatteLiveStatusCoordinator


type PapaplatteConfigEntry = ConfigEntry[PapaplatteRuntimeData]


class PapaplattePredictionsCoordinator(DataUpdateCoordinator[Predictions]):
    """Coordinator to manage fetching predictions from the API."""

    config_entry: PapaplatteConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PapaplatteConfigEntry) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=PREDICTIONS_UPDATE_INTERVAL,
        )
        self.api = PapaplatteApi(async_get_clientsession(hass))

    @override
    async def _async_update_data(self) -> Predictions:
        """Fetch the latest predictions from the API."""
        try:
            return await self.api.async_get_predictions()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Error communicating with the API: {err}") from err


class PapaplatteLiveStatusCoordinator(DataUpdateCoordinator[bool]):
    """Coordinator to manage fetching the current stream status from the API."""

    config_entry: PapaplatteConfigEntry

    def __init__(self, hass: HomeAssistant, entry: PapaplatteConfigEntry) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_live_status",
            update_interval=LIVE_STATUS_UPDATE_INTERVAL,
        )
        self.api = PapaplatteApi(async_get_clientsession(hass))

    @override
    async def _async_update_data(self) -> bool:
        """Fetch whether the stream is currently live."""
        try:
            return await self.api.async_get_stream_is_live()
        except (aiohttp.ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Error communicating with the API: {err}") from err
