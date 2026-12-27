# Wyze OG Talk (Home Assistant)

Local LAN control of the Wyze Cam OG (`GW_GC1`) with **video + two-way
talk**, no Wyze cloud, no Go sidecar, no env-var incantations.

Goal: replace the docker-wyze-bridge / gwell-proxy sidecar for OG cameras
with a pure-Python Home Assistant custom integration.

## Why

- ha-wyzeapi (cloud) has no audio sending and no local stream.
- docker-wyze-bridge needs a Go sidecar (`gwell-proxy`) plus a pile of
  env vars to stream an OG, and its Gwell path is receive-only.
- The OG LAN P2P protocol (Gwell/Kalay) was reverse-engineered by
  [PedroLabrador/wyze-og-re](https://github.com/PedroLabrador/wyze-og-re),
  including two-way talk. This integration is an independent
  implementation from the protocol facts documented there. That repo has
  no license; ask the author before redistributing derived code.

## Entities (planned)

- `camera.<name>` — live view (H.264 from the P2P session) + snapshots
- `media_player.<name>_speaker` — TTS announcements / `play_media`
  through the camera speaker (AMR-NB talk channel)

## Status: scaffold

What exists today:

- Integration skeleton: config flow, camera + media_player platforms
- Talk packet builder + AMR frame parser with tests
  (`custom_components/wyze_og_talk/protocol/talk.py`)
- Session/discovery module stubs with the wire facts documented inline

What does not exist yet:

- The P2P session itself (discovery, CALLING replay, KCP, RC5) — needs
  the one-time handshake capture (`wire/p2p_frames.json`, see wyze-og-re
  README) and a live camera to develop against
- Video decode/snapshot pipeline (ffmpeg)
- Session coexistence behavior vs. an existing bridge stream

## Setup (eventual)

1. Capture the handshake once (impersonate the camera, let the Wyze app
   talk to your computer) → `p2p_frames.json`
2. Copy `custom_components/wyze_og_talk` into HA `custom_components/`
3. Add the integration, give it the camera IP + frames file path
