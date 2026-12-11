"""The Kommt Kevin Online? integration."""

import asyncio

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import (
    PapaplatteConfigEntry,
    PapaplatteLiveStatusCoordinator,
    PapaplattePredictionsCoordinator,
    PapaplatteRuntimeData,
)

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: PapaplatteConfigEntry) -> None:
    """Set up Kommt Kevin Online? from a config entry."""
    predictions_coordinator = PapaplattePredictionsCoordinator(hass, entry)
    live_status_coordinator = PapaplatteLiveStatusCoordinator(hass, entry)
    await asyncio.gather(
        predictions_coordinator.async_config_entry_first_refresh(),
        live_status_coordinator.async_config_entry_first_refresh(),
    )

    entry.runtime_data = PapaplatteRuntimeData(
        predictions=predictions_coordinator,
        live_status=live_status_coordinator,
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)


async def async_unload_entry(hass: HomeAssistant, entry: PapaplatteConfigEntry) -> None:
    """Unload a config entry."""
    await hass.config_entries.async_unload_platforms_or_raise(entry, PLATFORMS)
