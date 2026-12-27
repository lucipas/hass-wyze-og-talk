"""Config flow for Wyze OG Talk."""

from __future__ import annotations

import ipaddress
import os
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult

from .const import CONF_CAMERA_IP, CONF_FRAMES_PATH, CONF_NAME, DEFAULT_NAME, DOMAIN


class WyzeOgTalkConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Wyze OG Talk."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                ipaddress.ip_address(user_input[CONF_CAMERA_IP])
            except ValueError:
                errors[CONF_CAMERA_IP] = "invalid_ip"
            if not os.path.isfile(user_input[CONF_FRAMES_PATH]):
                errors[CONF_FRAMES_PATH] = "frames_not_found"
            if not errors:
                await self.async_set_unique_id(user_input[CONF_CAMERA_IP])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=user_input[CONF_NAME], data=user_input
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                vol.Required(CONF_CAMERA_IP): str,
                vol.Required(CONF_FRAMES_PATH): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
