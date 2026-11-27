# `services/` — transport

Everything that talks to a backend, isolated so a transport change touches one directory.

| File | Responsibility |
|---|---|
| `g2pClient.ts` | The text-to-IPA service (`specs/api/openapi/g2p.v0.yaml`): `textToIpa`, `listG2pLanguages`, a 20 s timeout, and typed errors. Base URL from `VITE_G2P_BASE_URL`, default `/api` |

Components never call `fetch` themselves. Bongolese has no agent path, so there is no runtime
client here.
