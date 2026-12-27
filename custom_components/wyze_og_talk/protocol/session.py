"""LAN P2P session for the Wyze Cam OG — scaffold.

One session carries everything: H.264 video + mu-law audio down,
AMR talk up. The camera keeps ONE session per conv, so this session
must be the only one — running the docker-wyze-bridge sidecar against
the same camera at the same time will fight over it.

To implement, against a live camera + a captured handshake
(``p2p_frames.json``: hello / calling / avstreamctl):

1. Discovery: UDP broadcast probe, camera replies with its P2P port.
2. Replay the captured CALLING handshake (synthesized handshakes are
   ignored by the camera; replay works — wyze-og-re JOURNAL Phase 17/27).
3. KCP transport over UDP with the MTP wrapper; RC5-ECB media cipher,
   AV key from CALLING[120:128].
4. Demux media: H.264 NAL units + mu-law audio to subscribers.
5. Talk: see talk.py. Paced at 60 ms/packet from the session owner
   thread — the socket has exactly one owner.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable


class OgSession:
    """Owns the single P2P session to one camera."""

    def __init__(self, camera_ip: str, frames_path: str) -> None:
        self.camera_ip = camera_ip
        self.frames_path = frames_path
        self._video_subscribers: list[Callable[[bytes], None]] = []
        self._task: asyncio.Task | None = None

    @property
    def connected(self) -> bool:
        return self._task is not None and not self._task.done()

    def subscribe_video(self, callback: Callable[[bytes], None]) -> None:
        """Register for raw H.264 access units."""
        self._video_subscribers.append(callback)

    async def async_start(self) -> None:
        raise NotImplementedError(
            "P2P session not implemented yet: needs handshake capture "
            "(p2p_frames.json) and live-camera development"
        )

    async def async_stop(self) -> None:
        if self._task is not None:
            self._task.cancel()
            self._task = None

    async def async_speak_amr(self, amr_data: bytes) -> None:
        """Play AMR-NB audio through the camera speaker."""
        raise NotImplementedError("talk path needs the live session first")
