# Use MUI v9 for the web client

> **Status:** Proposed

Agreed by the project owner on 2026-11-27. Not yet executed: no front-end code exists. This record
moves to `Shipped` when the client scaffold lands with MUI installed.

## Context

`CLAUDE.md` fixed the front end as React with strict TypeScript but named no component library. It
is vendored from ContextEng and drift-checked in CI, so a project-specific choice could not be
written there without being flagged and overwritten. The choice needed a project-owned home before
any client code was written, so the first component did not set the standard by accident.

On the decision date the current release of `@mui/material` was 9.6.0. Its peer dependencies were
React 17, 18 or 19 and Emotion 11; v10 existed only as an alpha.

## Decision

The web client in `frontend/web/` used **MUI v9** (`@mui/material`, pinned to `^9`) as its single
component library and design system.

- **MUI owned the application chrome:** layout, inputs, buttons, dialogs, the language picker,
  typography, and light and dark theming.
- **Styling went through the MUI theme** and its default Emotion engine. No second component
  library and no parallel CSS framework were added alongside it.
- **Product-specific visuals were custom components** that read their colours and type from the MUI
  theme: the stroke notation, the live onset display and the on-screen IPA keyboard.
- **A major-version upgrade required a new record** superseding this one.

## Alternatives considered

None were evaluated. MUI v9 was the owner's stack choice, stated directly; this record exists to
make that choice binding and discoverable, not to justify it against competitors.

## Consequences

- Every contributor and agent had one answer to "which component do I use?", and reviews could
  reject a second UI library by pointing here.
- The client took on Emotion as a runtime styling dependency, with its bundle and render cost. That
  mattered because audio scheduling and decoding shared the device; audio work stayed off the main
  thread (AudioWorklet and a worker) partly for that reason.
- The percussion notation and audio displays gained nothing from MUI beyond theming and had to be
  built and made accessible by hand.
- The pin to `^9` meant v10, once stable, was a deliberate migration and not an incidental bump.
- `docs/PRD.md` and `README.md` were updated in the same change to name MUI v9 in the planned
  architecture.
