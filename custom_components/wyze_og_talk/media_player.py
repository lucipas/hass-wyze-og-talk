"""Media player platform: the OG's speaker.

Announcements/TTS land here via play_media; audio is transcoded to
AMR-NB with ffmpeg (2x-slow content, per the camera's 16 kHz DAC
quirk) and paced onto the talk channel by the session.
"""

from __future__ import annotations

from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_NAME, DOMAIN
from .protocol import OgSession


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    session: OgSession = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([WyzeOgSpeaker(session, entry)])


class WyzeOgSpeaker(MediaPlayerEntity):
    """Speak through the camera."""

    _attr_has_entity_name = True
    _attr_name = "Speaker"
    _attr_supported_features = MediaPlayerEntityFeature.PLAY_MEDIA
    _attr_state = MediaPlayerState.IDLE

    def __init__(self, session: OgSession, entry: ConfigEntry) -> None:
        self._session = session
        self._attr_unique_id = f"{entry.entry_id}_speaker"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": entry.data[CONF_NAME],
            "manufacturer": "Wyze",
            "model": "Cam OG (GW_GC1)",
        }

    @property
    def available(self) -> bool:
        return self._session.connected

    async def async_play_media(self, media_type: str, media_id: str, **kwargs) -> None:
        # TODO: fetch media_id, ffmpeg -> AMR-NB (asetrate for 2x-slow
        # content, libopencore_amrnb 12.2k), session.async_speak_amr().
        raise NotImplementedError("talk path needs the live session first")
