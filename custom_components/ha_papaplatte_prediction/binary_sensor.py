"""Binary sensors for the Kommt Kevin Online? integration."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import override

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import Predictions
from .const import DOMAIN, EVENT_TYPE_LIVE
from .coordinator import (
    PapaplatteConfigEntry,
    PapaplatteLiveStatusCoordinator,
    PapaplattePredictionsCoordinator,
)


@dataclass(frozen=True, kw_only=True)
class PapaplatteBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes a predictions-based Kommt Kevin Online? binary sensor."""

    is_on_fn: Callable[[Predictions], bool | None]


@dataclass(frozen=True, kw_only=True)
class PapaplatteLiveNowEntityDescription(BinarySensorEntityDescription):
    """Describes the live status Kommt Kevin Online? binary sensor."""

    is_on_fn: Callable[[bool], bool]


PREDICTION_BINARY_SENSORS: tuple[PapaplatteBinarySensorEntityDescription, ...] = (
    PapaplatteBinarySensorEntityDescription(
        key="live_today",
        translation_key="live_today",
        is_on_fn=lambda predictions: (
            None
            if predictions.today is None
            else predictions.today.event_type == EVENT_TYPE_LIVE
        ),
    ),
    PapaplatteBinarySensorEntityDescription(
        key="was_live_today",
        translation_key="was_live_today",
        is_on_fn=lambda predictions: predictions.has_streamed_today,
    ),
)

LIVE_NOW_BINARY_SENSOR = PapaplatteLiveNowEntityDescription(
    key="live_now",
    translation_key="live_now",
    is_on_fn=lambda is_live: is_live,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PapaplatteConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the binary sensors from a config entry."""
    runtime_data = entry.runtime_data
    async_add_entities(
        [
            *(
                PapaplatteBinarySensor(runtime_data.predictions, entry, description)
                for description in PREDICTION_BINARY_SENSORS
            ),
            PapaplatteLiveNowBinarySensor(
                runtime_data.live_status, entry, LIVE_NOW_BINARY_SENSOR
            ),
        ]
    )


class PapaplatteBinarySensor(
    CoordinatorEntity[PapaplattePredictionsCoordinator], BinarySensorEntity
):
    """Binary sensor based on the daily predictions."""

    entity_description: PapaplatteBinarySensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PapaplattePredictionsCoordinator,
        entry: PapaplatteConfigEntry,
        description: PapaplatteBinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Kommt Kevin Online?",
        )

    @property
    @override
    def is_on(self) -> bool | None:
        """Return the state of the sensor, or None if there is no prediction."""
        return self.entity_description.is_on_fn(self.coordinator.data)

    @property
    @override
    def extra_state_attributes(self) -> dict[str, str | None]:
        """Expose the raw event type so values other than live/offday stay visible."""
        today = self.coordinator.data.today
        return {"event_type": today.event_type if today is not None else None}


class PapaplatteLiveNowBinarySensor(
    CoordinatorEntity[PapaplatteLiveStatusCoordinator], BinarySensorEntity
):
    """Binary sensor indicating whether the stream is live right now."""

    entity_description: PapaplatteLiveNowEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PapaplatteLiveStatusCoordinator,
        entry: PapaplatteConfigEntry,
        description: PapaplatteLiveNowEntityDescription,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Kommt Kevin Online?",
        )

    @property
    @override
    def is_on(self) -> bool:
        """Return true if the stream is live right now."""
        return self.entity_description.is_on_fn(self.coordinator.data)
