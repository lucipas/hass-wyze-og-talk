"""Camera platform: live view from the OG's P2P session.

Replaces the bridge's generic RTSP camera. The session delivers raw
H.264; snapshots and the MJPEG fallback go through ffmpeg. A native
stream source (for HA's stream component / go2rtc) is future work —
likely a tiny local RTSP or HLS muxer fed by the session.
"""

from __future__ import annotations

from homeassistant.components.camera import Camera
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_NAME, DOMAIN
from .protocol import OgSession


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    session: OgSession = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([WyzeOgCamera(session, entry)])


class WyzeOgCamera(Camera):
    """The OG's live view."""

    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, session: OgSession, entry: ConfigEntry) -> None:
        super().__init__()
        self._session = session
        self._attr_unique_id = f"{entry.entry_id}_camera"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": entry.data[CONF_NAME],
            "manufacturer": "Wyze",
            "model": "Cam OG (GW_GC1)",
        }

    @property
    def available(self) -> bool:
        return self._session.connected

    async def async_camera_image(
        self, width: int | None = None, height: int | None = None
    ) -> bytes | None:
        # TODO: grab latest H.264 access unit, decode one frame via ffmpeg.
        return None
