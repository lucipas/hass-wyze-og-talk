"""Standalone tests for the talk wire format (no HA imports)."""

import struct
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).parent.parent / "custom_components" / "wyze_og_talk"),
)

from protocol.talk import (  # noqa: E402
    PLAINTEXT_LEN,
    build_talk_packet,
    encrypt_talk_packet,
    parse_amr_frames,
)

# One 12.2 kbit/s AMR-NB frame: ToC 0x3c + 31 payload bytes.
FRAME = bytes([0x3C]) + bytes(range(31))


def test_parse_amr_with_magic():
    frames = list(parse_amr_frames(b"#!AMR\n" + FRAME * 6))
    assert frames == [FRAME] * 6


def test_parse_amr_sid_frame():
    sid = bytes([(8 << 3)]) + bytes(5)  # FT=8, 5 payload bytes
    assert list(parse_amr_frames(sid + FRAME)) == [sid, FRAME]


def test_parse_amr_truncated():
    try:
        list(parse_amr_frames(FRAME[:10]))
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_build_talk_packet_layout():
    packet = build_talk_packet([FRAME] * 6, counter=60)
    assert len(packet) == PLAINTEXT_LEN == 226
    assert packet[:4] == b"\xff\xff\xff\x88"
    assert struct.unpack("<I", packet[4:8])[0] == 3
    assert struct.unpack("<I", packet[20:24])[0] == 60
    assert struct.unpack("<HHH", packet[28:34]) == (64, 64, 64)
    assert packet[34:66] == FRAME
    assert packet[-32:] == FRAME


def test_build_talk_packet_pads_short_frames():
    sid = bytes([(8 << 3)]) + bytes(5)
    packet = build_talk_packet([sid] + [FRAME] * 5, counter=0)
    assert packet[34:40] == sid
    assert packet[40:66] == bytes(26)


def test_encrypt_leaves_tail_clear():
    packet = build_talk_packet([FRAME] * 6, counter=0)
    encrypted = encrypt_talk_packet(packet, lambda block: block[::-1])
    assert len(encrypted) == PLAINTEXT_LEN
    assert encrypted[-2:] == packet[-2:]
    assert encrypted[:8] == packet[:8][::-1]
