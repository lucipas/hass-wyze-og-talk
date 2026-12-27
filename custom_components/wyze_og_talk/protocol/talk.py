"""Two-way talk wire format for the Wyze Cam OG (GW_GC1).

Pure functions, no Home Assistant imports, so they can be unit-tested
standalone. Protocol facts from PedroLabrador/wyze-og-re
``P2P_PROTOCOL.md`` section 13 (independent implementation).

Summary of the talk channel:

- Audio is AMR-NB, 12.2 kbit/s mode (FT=7), RFC 4867 octet-aligned.
- Six 20 ms frames ride in one 226-byte plaintext packet (120 ms).
- The packet is RC5-ECB encrypted with the session AV key, except the
  final 2 bytes, which the app leaves in the clear (226 is not a
  multiple of the 8-byte RC5 block).
- The camera plays 8 kHz AMR through a 16 kHz DAC, so content must be
  fed 2x slow and packets paced every 60 ms, not 120 ms.
"""

from __future__ import annotations

import struct
from collections.abc import Iterator

AV_SYNC = b"\xff\xff\xff\x88"
MEDIA_TYPE_TALK = 3

FRAMES_PER_PACKET = 6
FRAME_SECONDS = 0.020
PACKET_SECONDS = FRAMES_PER_PACKET * FRAME_SECONDS  # 120 ms declared
# Real pacing: camera consumes declared audio at 2x speed.
PACKET_PACING_SECONDS = PACKET_SECONDS / 2  # 60 ms
COUNTER_STEP = 60  # what the app advances the counter by, per packet

PLAINTEXT_LEN = 226

# Speech bytes per AMR-NB mode, ToC octet aside (RFC 4867 table 1).
AMR_PAYLOAD_BYTES = (12, 13, 15, 17, 19, 20, 26, 31, 5, 0, 0, 0, 0, 0, 0, 0)

# The two short frames the app sends when the talk button goes down.
# Not strictly needed to open the audio path, sent to match the app.
TALK_OPEN_FRAMES = (
    bytes.fromhex(
        "ffff ff88 0201 0000 0507 0001 803e 0000 4001 000f f000 0000 4001 0000"
        .replace(" ", "")
    ),
)


def parse_amr_frames(data: bytes) -> Iterator[bytes]:
    """Yield AMR-NB frames (ToC + payload) from an octet-aligned stream.

    Accepts a raw ``.amr`` payload with or without the ``#!AMR\\n`` magic.
    Raises ValueError on a truncated frame.
    """
    if data.startswith(b"#!AMR\n"):
        data = data[6:]
    offset = 0
    while offset < len(data):
        toc = data[offset]
        frame_type = (toc >> 3) & 0x0F
        size = 1 + AMR_PAYLOAD_BYTES[frame_type]
        frame = data[offset : offset + size]
        if len(frame) < size:
            raise ValueError(
                f"truncated AMR frame at {offset}: want {size}, got {len(frame)}"
            )
        yield frame
        offset += size


def build_talk_packet(frames: list[bytes], counter: int) -> bytes:
    """Build one 226-byte talk plaintext from six AMR-NB frames.

    Frames shorter than the 12.2 kbit/s size (e.g. SID/NO_DATA from a
    silent encoder) are zero-padded to the 32-byte sub-frame slot.
    """
    if len(frames) != FRAMES_PER_PACKET:
        raise ValueError(f"need {FRAMES_PER_PACKET} frames, got {len(frames)}")
    packet = bytearray()
    packet += AV_SYNC
    packet += struct.pack("<I", MEDIA_TYPE_TALK)
    packet += bytes(12)
    packet += struct.pack("<I", counter & 0xFFFFFFFF)
    packet += bytes(4)
    packet += struct.pack("<HHH", 64, 64, 64)
    for frame in frames:
        if len(frame) > 32:
            raise ValueError(f"AMR frame too large: {len(frame)} bytes")
        packet += frame.ljust(32, b"\x00")
    assert len(packet) == PLAINTEXT_LEN, len(packet)
    return bytes(packet)


def encrypt_talk_packet(plaintext: bytes, rc5_encrypt_block) -> bytes:
    """RC5-ECB encrypt all but the trailing 2 bytes, matching the app.

    ``rc5_encrypt_block`` takes one 8-byte block and returns 8 bytes;
    the session layer supplies it once the AV key is derived.
    """
    if len(plaintext) != PLAINTEXT_LEN:
        raise ValueError(f"talk plaintext must be {PLAINTEXT_LEN} bytes")
    body, tail = plaintext[:-2], plaintext[-2:]
    encrypted = b"".join(
        rc5_encrypt_block(body[i : i + 8]) for i in range(0, len(body), 8)
    )
    return encrypted + tail
