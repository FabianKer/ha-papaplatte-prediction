"""Config flow for the Kommt Kevin Online? integration."""

import logging
from typing import Any, override

import aiohttp
import probatio

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import PapaplatteApi
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


async def validate_input(hass: HomeAssistant) -> None:
    """Validate the public predictions endpoint is reachable."""
    api = PapaplatteApi(async_get_clientsession(hass))
    try:
        await api.async_get_predictions()
    except (aiohttp.ClientError, TimeoutError) as err:
        raise CannotConnect from err


class PapaplatteConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Kommt Kevin Online?."""

    VERSION = 1

    @override
    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                await validate_input(self.hass)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected exception")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(DOMAIN)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="Kommt Kevin Online?", data={})

        return self.async_show_form(
            step_id="user", data_schema=probatio.Schema({}), errors=errors
        )


class CannotConnect(Exception):
    """Error to indicate we cannot connect."""
