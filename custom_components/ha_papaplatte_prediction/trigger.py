"""Triggers for the Kommt Kevin Online? integration."""

from typing import override

from homeassistant.components.binary_sensor import DOMAIN as BINARY_SENSOR_DOMAIN
from homeassistant.const import ATTR_ENTITY_ID, STATE_ON
from homeassistant.core import (
    CALLBACK_TYPE,
    Event,
    EventStateChangedData,
    HomeAssistant,
    callback,
)
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.trigger import (
    Trigger,
    TriggerActionRunner,
    TriggerNotTriggeredReporter,
)
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN

LIVE_NOW_SENSOR_KEY = "live_now"


def _live_now_entity_ids(hass: HomeAssistant) -> list[str]:
    """Return the entity ids of the live now binary sensors of all config entries."""
    registry = er.async_get(hass)
    return [
        entity_id
        for entry in hass.config_entries.async_entries(DOMAIN)
        if (
            entity_id := registry.async_get_entity_id(
                BINARY_SENSOR_DOMAIN, DOMAIN, f"{entry.entry_id}_{LIVE_NOW_SENSOR_KEY}"
            )
        )
    ]


class LiveStartedTrigger(Trigger):
    """Trigger when Papaplatte comes online (the live now sensor turns on)."""

    @classmethod
    @override
    async def async_validate_config(
        cls, hass: HomeAssistant, config: ConfigType
    ) -> ConfigType:
        """Validate config."""
        return config

    @override
    async def async_attach_runner(
        self,
        run_action: TriggerActionRunner,
        did_not_trigger: TriggerNotTriggeredReporter | None = None,
    ) -> CALLBACK_TYPE:
        """Attach the trigger to an action runner."""

        @callback
        def _on_state_change(event: Event[EventStateChangedData]) -> None:
            from_state = event.data["old_state"]
            to_state = event.data["new_state"]
            was_on = from_state is not None and from_state.state == STATE_ON
            if to_state is None or to_state.state != STATE_ON or was_on:
                return
            run_action(
                {
                    ATTR_ENTITY_ID: event.data["entity_id"],
                    "from_state": from_state,
                    "to_state": to_state,
                },
                f"{event.data['entity_id']} turned on",
                event.context,
            )

        return async_track_state_change_event(
            self._hass, _live_now_entity_ids(self._hass), _on_state_change
        )


TRIGGERS: dict[str, type[Trigger]] = {
    "live_started": LiveStartedTrigger,
}


async def async_get_triggers(hass: HomeAssistant) -> dict[str, type[Trigger]]:
    """Return the triggers for Kommt Kevin Online?."""
    return TRIGGERS
