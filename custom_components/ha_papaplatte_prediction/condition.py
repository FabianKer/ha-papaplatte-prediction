"""Conditions for the Kommt Kevin Online? integration."""

from typing import Unpack, override

from homeassistant.components.binary_sensor import DOMAIN as BINARY_SENSOR_DOMAIN
from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.condition import (
    Condition,
    ConditionCheckParams,
    ConditionConfig,
)
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN


def _make_binary_sensor_condition(
    sensor_key: str, expected_state: str
) -> type[Condition]:
    """Create a condition checking one of the integration's binary sensors."""

    class PapaplatteBinarySensorCondition(Condition):
        """Condition on the state of a Kommt Kevin Online? binary sensor."""

        @classmethod
        @override
        async def async_validate_config(
            cls, hass: HomeAssistant, config: ConfigType
        ) -> ConfigType:
            """Validate config."""
            return config

        def __init__(self, hass: HomeAssistant, config: ConditionConfig) -> None:
            """Initialize the condition."""
            super().__init__(hass, config)
            self._sensor_key = sensor_key
            self._expected_state = expected_state

        @override
        def _async_check(self, **kwargs: Unpack[ConditionCheckParams]) -> bool:
            registry = er.async_get(self._hass)
            for entry in self._hass.config_entries.async_entries(DOMAIN):
                entity_id = registry.async_get_entity_id(
                    BINARY_SENSOR_DOMAIN, DOMAIN, f"{entry.entry_id}_{self._sensor_key}"
                )
                if entity_id is None:
                    continue
                state = self._hass.states.get(entity_id)
                if state is not None and state.state == self._expected_state:
                    return True
            return False

    return PapaplatteBinarySensorCondition


CONDITIONS: dict[str, type[Condition]] = {
    "live_now_on": _make_binary_sensor_condition("live_now", STATE_ON),
    "live_now_off": _make_binary_sensor_condition("live_now", STATE_OFF),
    "live_today_on": _make_binary_sensor_condition("live_today", STATE_ON),
    "live_today_off": _make_binary_sensor_condition("live_today", STATE_OFF),
    "was_live_today_on": _make_binary_sensor_condition("was_live_today", STATE_ON),
    "was_live_today_off": _make_binary_sensor_condition("was_live_today", STATE_OFF),
}


async def async_get_conditions(hass: HomeAssistant) -> dict[str, type[Condition]]:
    """Return the conditions for Kommt Kevin Online?."""
    return CONDITIONS
