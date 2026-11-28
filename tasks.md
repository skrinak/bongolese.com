# tasks.md

The in-flight work ledger. One of exactly three files at the repository root, because an agent loads
it every session — it answers "what is happening right now?"

**Keep it current or delete the stale parts.** A ledger nobody trusts is worse than no ledger: it
gets skimmed, and the skimming becomes a habit.

## Format

Section per workstream. Checkbox per task, with a status tag and a one-line outcome once done —
the outcome is the part future-you needs, not the checkbox.

```markdown
## <Workstream> — <what it delivers>

Tracking `decisions/YYYY-MM-DD - Design.md`. That record holds the full task detail
(verification criteria, dependencies, parallel markers); this file tracks section-level status.

- [x] 1. <Task> `[completed]` — <what actually happened, incl. anything surprising>
- [ ] 2. <Task> `[in-progress]`
- [ ] 3. <Task> `[pending]` [PARALLEL: 4]
- [ ] 4. **USER: <thing only a human can do>** `[pending — user-owned]`
```

## Conventions

- **Detail lives in `decisions/`, status lives here.** Do not duplicate a task list into both — they
  drift, and then neither is trusted.
- **Mark user-owned items explicitly.** Secret rotation, account provisioning, vendor approvals. They
  block, and an agent cannot clear them.
- **Archive completed workstreams into `decisions/` at release boundaries.** A finished ledger *is* a
  record; leaving it here makes root markdown grow without bound.
- **Never rename this file** — no `TASKS.md`, no `todo.md`. Root markdown is exactly three files.

---

## App v0 — first runnable client

Code in `frontend/web/` and `backend/lambda/g2p/`; the codec as built is `docs/codec.md`.

- [x] 1. Text-to-IPA Lambda handler and contract `specs/api/openapi/g2p.v0.yaml` `[completed]` — eSpeak NG for 7 languages, Epitran for 8, none for 6 (IPA only); 45 tests; runs locally through the Vite dev route
- [x] 2. Codec v1: symbol table `specs/codec/symbols.v0.json`, frame, Reed–Solomon, timeline layout `[completed]` — digital round trip exact for all 21 codebook languages at up to 12% swing
- [x] 3. Kit export and React/MUI v9 app: Compose, Listen, Kit `[completed]` — verified in Chrome: compose → decode returns the exact text
- [ ] 4. Shorten phrases: "Hello, world!" takes ~33 s against the PRD's 10 words in <20 s `[pending]` — spelling residual (M4), smaller call/header, parity tuned on device data, sparser timelines
- [ ] 5. Over-the-air classifier trained on device recordings (M3) `[pending]` (needs M0 task 4)
- [ ] 6. **USER: agree Capacitor for the native wrappers (D3 record)** `[pending — user-owned]`
- [x] 7. Deploy the text-to-IPA service `[completed]` — stack `BongoleseG2p` (us-east-1): arm64 container Lambda + API Gateway `v0`, CORS limited to the web origin (now https://bongolese.com), 5 req/s. Hosted app at https://dpxcj177comrd.cloudfront.net/bongolese/ converts and decodes typed text; cold start ~3 s
- [ ] 9. Offline English lexicon for the native apps `[pending]` — `decisions/2026-11-27 - English lexicon in the client for offline use.md`; do it when iOS work starts
- [x] 12. Home-page intro, Help page and sample contributions `[completed]` — stack `BongoleseContributions`: private bucket, presigned uploads, EventBridge → SNS email; tested from the live origin
- [ ] 13. **USER: confirm the SNS subscription email sent to the contributions notification address** `[pending — user-owned]` — no upload emails are delivered until confirmed
- [ ] 14. Mobile playback fix deployed (audio unlocked inside the tap, iOS playback session, errors shown) `[in-progress]` — needs confirmation on the user's phone
- [x] 15. Mridangam separability test `[completed]` — max 3 separable strokes alone, only ta joins the current kit; treble strokes viable, bass strokes not. Targets and set-aside strokes in `decisions/2026-11-27 - Indian kit stroke targets.md`; Help page list updated
- [x] 16. Prioritised recording wishlist for musicians `[completed]` — `vision/Percussion recording wishlist.md`, ready to circulate
- [x] 11. **USER: decide D5** `[completed]` — volunteer recordings, no commissions, under the CC0 Bongolese Contributor Agreement; enforced and recorded per upload (version + SHA-256)
- [ ] 17. **USER: have a lawyer review `specs/legal/contributor-agreement.v1.md`** `[pending — user-owned]` — drafted without legal review
- [x] 10. Give Bongolese its own CloudFront distribution and domain `[completed]` — https://bongolese.com: stack `BongoleseWeb` (private bucket, CloudFront `E241EPMULUHN40`, ACM cert, Route 53 aliases, www redirect); APIs now allow only this origin; the old test address redirects here
- [ ] 8. **USER: decide whether to delete the unused `backend/runtime/` (no agent loop in this product)** `[pending — user-owned]`

## M0 — Research spikes

Tracking `decisions/2026-11-27 - M0 research spikes.md`. That record holds the scope, exit criteria
and verdicts; this file tracks section-level status.

- [x] 1. S1 Text-to-IPA bake-off: eSpeak NG, Epitran, CharsiuG2P against WikiPron on 10 languages `[completed]` — no engine covers all 10; best engine per language ranges from 3.4% (French, CharsiuG2P) to 36% phone error (Swahili, Epitran, inflated by notation). Only Epitran covers Yorùbá, Zulu, Swahili. CharsiuG2P has 74 languages, not ~100
- [x] 2. S2 Stroke separability in simulation, and clave coexistence `[completed]` — 13 strokes max under 1% pairwise confusion; best sets are bells, shakers, darbuka, tambourine, clap, woodblock and contain no VCSL bongo or conga. Reserved timeline slots chosen (97.8% clave hits vs 91.4% overlaid). Hardware kit and `runbooks/Hardware channel test.md` ready
- [x] 3. S3 Timeline sources and draft codebook; browser audio constraints `[completed]` — 21-entry codebook v0.1.0 in `specs/timelines/codebook.v0.json`; minimum distance 2 (Ewe–Fon, Spanish/Portuguese/Lingala), so decoding must vote across cycles. Religious patterns excluded. Chrome may not honour processing-off constraints; Safari/iOS unknown
- [ ] 4. **USER: run the hardware channel test on at least one phone and one laptop** `[pending — user-owned]` (needs 2)
- [ ] 5. **USER: audition the VCSL candidate strokes** `[pending — user-owned]` (needs 2)
- [x] 6. **USER: decide D1–D4** `[completed]` — 2026-11-27: D1 exact text; D2 eSpeak NG server-side; D3 web plus iOS and Android from the start; D4 add drum-kit sounds to the pool. One record each in `decisions/`
- [x] 6a. S2 re-run with drum-kit candidates (D4) `[completed]` — 24 strokes max under 1% (partly a method change, see D4 record). Provisional M1 alphabet: unconstrained 16, 99.6% at air20, 6 kit sounds, no kick or tom heads (bass-dependent). Kit-led 16 with kick/snare/hat costs 0.9 points. 12- and 8-sets too small for two-stroke figures
- [ ] 6b. **USER: agree the Capacitor approach for native apps proposed in the D3 record** `[pending — user-owned]`
- [ ] 7. Record verdicts, resolve the PRD's [verify] items, update `docs/PRD.md` `[pending]` (needs 1–6)

## Getting started

- [x] 1. Rename the repo, directory and remote off `groundwork` onto the product name `[completed]` — published as `skrinak/bongolese.com`; `origin` points there
- [x] 2. Replace `README.md` with what this project actually is `[completed]`
- [x] 3. Write the opening brief and generate `docs/PRD.md` `[completed]` — written from research, not the ContextEng PRD prompt; four decisions (D1–D4) still open in it
- [ ] 4. Delete the buckets and code directories this project does not need `[pending]`
- [x] 5. Record the first architectural decision in `decisions/` `[completed]` — MUI v9 for the web client, `decisions/2026-11-27 - Use MUI v9 for the web client.md`
