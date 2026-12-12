"""Sensors for the Kommt Kevin Online? integration."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import override

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import Predictions
from .const import DOMAIN
from .coordinator import PapaplatteConfigEntry, PapaplattePredictionsCoordinator


@dataclass(frozen=True, kw_only=True)
class PapaplatteSensorEntityDescription(SensorEntityDescription):
    """Describes a Kommt Kevin Online? sensor."""

    value_fn: Callable[[Predictions], datetime | None]


SENSORS: tuple[PapaplatteSensorEntityDescription, ...] = (
    PapaplatteSensorEntityDescription(
        key="next_live",
        translation_key="next_live",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda predictions: (
            predictions.next_live.date if predictions.next_live is not None else None
        ),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PapaplatteConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors from a config entry."""
    coordinator = entry.runtime_data.predictions
    async_add_entities(
        PapaplatteSensor(coordinator, entry, description) for description in SENSORS
    )


class PapaplatteSensor(
    CoordinatorEntity[PapaplattePredictionsCoordinator], SensorEntity
):
    """Sensor exposing the predicted date of the next live stream."""

    entity_description: PapaplatteSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PapaplattePredictionsCoordinator,
        entry: PapaplatteConfigEntry,
        description: PapaplatteSensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Kommt Kevin Online?",
        )

    @property
    @override
    def native_value(self) -> datetime | None:
        """Return the predicted date of the next live stream, or None if unknown."""
        return self.entity_description.value_fn(self.coordinator.data)
