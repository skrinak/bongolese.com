# D2 — Run eSpeak NG server-side

> **Status:** Proposed

Chosen by the project owner on 2026-11-27. Not yet executed: the text-to-IPA service does not exist.
This record moves to `Shipped` when that service is deployed.

## Context

M0 spike S1 measured eSpeak NG 1.52.0 as the best text-to-IPA engine for English and Arabic and a
broad fallback with 140 voices. It is licensed GPL-3.0-or-later. Shipping it to the client, for
example compiled to WebAssembly, would have distributed GPL code and required the client to be
GPL-compatible. Epitran and PanPhon (MIT) and CharsiuG2P (MIT) carried no such obligation.

## Decision

eSpeak NG ran only inside the server-side text-to-IPA service: Python on AWS Lambda behind API
Gateway, packaged as a container image. No GPL code shipped in the web or native clients. The
client sent text to the service and received IPA back.

## Alternatives considered

- **eSpeak NG in the browser, with a GPL client.** Full offline encoding, at the cost of
  releasing the whole client under GPL v3. Rejected.

## Consequences

- The clients stayed free to take any licence.
- Encoding typed text needed a network connection. Decoding, and encoding direct IPA input,
  still worked offline.
- Text left the device for the service. The PRD's privacy requirement N2 already limited it to
  our own service.
- A per-language engine choice (S1) could change on the server without a client release.
