# `frontend/web/` — the Bongolese app

The client: TypeScript (strict), React 19, MUI v9, built with Vite and installable as a PWA. It
encodes text or IPA into a groove, plays it, exports WAV, and decodes recordings or audio files.
The same client will be wrapped for iOS and Android (D3); that wrapper is not built yet.

## Running it

Prerequisites: Node 20+, and for typed text (not direct IPA) `uv` plus `espeak-ng`
(`brew install espeak-ng`), because the dev server runs the text-to-IPA Lambda handler locally.

```bash
npm install
npm run dev          # http://localhost:5173
npm test             # codec and audio round-trip tests
npm run lint
npm run typecheck
npm run build
```

`/api/g2p` in the dev server spawns `uv run --project backend/lambda/g2p python -m g2p.local` per
request, emulating API Gateway → Lambda. In a deployed build, set `VITE_G2P_BASE_URL` to the API
Gateway stage URL. Direct IPA input, playback and decoding never call it.

## Layout

```
devServer/        Vite plugin for the local /api/g2p route
public/kit/v0/    The 16-stroke kit and claves (CC0, exported by utils/strokelab export_kit)
public/worklets/  The microphone recorder AudioWorklet
src/codec/        Pure TypeScript, no DOM: symbols, timelines, frame, Reed–Solomon, checksums
src/audio/        Kit loading, arranging, rendering, playback, capture, decoding (and its worker)
src/services/     The text-to-IPA client
src/state/        Shared app state: kit, player, the phrase handed from Compose to Listen
src/components/   UI pieces: notation grid, token strip, IPA keyboard, language picker
src/pages/        Compose, Listen, Kit
```

The codec format is documented in [`docs/codec.md`](../../docs/codec.md). Keep `src/codec/` free
of DOM and Web Audio imports so it can be reused by the native apps and tests.

## Microphone capture

`src/audio/capture.ts` asks for echo cancellation, noise suppression and gain control off, reads
back what the browser actually applied, and warns on the Listen page when processing stayed on.
M0 found Chrome may ignore the request; the native apps exist to remove that dependency.
