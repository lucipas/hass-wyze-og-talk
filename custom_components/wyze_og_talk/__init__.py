"""Wyze OG Talk: local video + two-way talk for the Wyze Cam OG."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_CAMERA_IP, CONF_FRAMES_PATH, DOMAIN
from .protocol import OgSession

PLATFORMS = [Platform.CAMERA, Platform.MEDIA_PLAYER]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    session = OgSession(
        camera_ip=entry.data[CONF_CAMERA_IP],
        frames_path=entry.data[CONF_FRAMES_PATH],
    )
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = session
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    session: OgSession = hass.data[DOMAIN].pop(entry.entry_id)
    await session.async_stop()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
