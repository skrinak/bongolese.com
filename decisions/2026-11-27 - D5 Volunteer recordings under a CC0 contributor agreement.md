# D5 — Volunteer recordings under a CC0 contributor agreement

> **Status:** Shipped (2026-11-27)

Chosen by the project owner on 2026-11-27: option 1 (record the instruments ourselves), but with no
commissions, and "anything that is uploaded becomes open source with the appropriate formal
features".

## Context

The Indian percussion kit needed samples that could ship in the apps. No open sample set covered
the instruments (PRD 2.10). The CompMusic mridangam recordings are CC BY-NC, and commercial packs
usually forbid redistributing raw samples. The Help page's upload form already asked contributors
to dedicate recordings to CC0, but only with a one-line checkbox.

## Decision

- **Source:** new kits are built from volunteer recordings uploaded through the Help page. There
  are no paid or commissioned sessions.
- **Agreement:** every upload is made under the **Bongolese Contributor Agreement**
  ([`specs/legal/contributor-agreement.v1.md`](../specs/legal/contributor-agreement.v1.md)). It
  covers:
  - a CC0 1.0 public-domain dedication, with the CC0 fallback licence, covering copyright,
    performers' and recording rights, and database rights
  - the contributor's promises: own work, consent of every performer, no material from other
    recordings or works, no conflicting obligations, 18 or over or a guardian's consent
  - a moral-rights waiver
  - no payment and no obligation to use the recordings
  - credit as a courtesy
  - personal data handling and deletion on request
  - withdrawal limited to future versions
  - versioning
- **Acceptance is explicit and recorded.** The form requires ticking the agreement, and can show
  it in a dialog. Each upload sends the agreement version and the SHA-256 of the exact text shown.
  The service rejects any other version or text, and stores version, hash, effective date and
  acceptance time in the upload's metadata.
- **Drift is caught by tests.** Python and TypeScript tests fail if the published text, the hash
  the service accepts and the text the app bundles ever disagree.

## Alternatives considered

- **MIT, as the owner suggested.** MIT is written for software. Its notice requirement applies to
  "copies or substantial portions of the Software", and it does not address performers' or
  recording rights. CC0 is the standard for open sample libraries, and the current kit's library
  already uses it. The owner's intent, "open source with formal features", is met by CC0 plus the
  agreement.
- **CC BY 4.0.** It guarantees credit, but every redistribution of every sample would have to
  carry attribution. That is burdensome inside apps and for anyone reusing the kits. Credit is
  offered as a courtesy instead.
- **Commissioned recordings or a commercial pack.** Ruled out by the owner.

## Consequences

- Every sample that comes in can ship and be reused by anyone, with no licence tracking per
  sample.
- The Indian kit depends on volunteers. `vision/Percussion recording wishlist.md` is the brief
  to circulate, and its commissioned-sessions line was removed.
- The agreement was drafted without legal review. A lawyer should review it before it is relied
  on widely, and any change becomes a new version file and a code release; a published version is
  never edited.
- Contributor names and emails are personal data held under the agreement's promises: private,
  used only for credit and questions about the recording, deleted on request.
