# English lexicon in the client for offline use

> **Status:** Proposed

Agreed by the project owner on 2026-11-27 as the plan for when the iOS app is built. Not executed:
the server-side text-to-IPA service (D2) is the path in use. This record moves to `In-progress`
when native work starts.

## Context

Typed text needs the text-to-IPA service, which runs on AWS Lambda because eSpeak NG is GPL (D2).
That leaves the client with no way to convert text offline. Offline matters most in the native
apps (D3), where a phone may have no connection while a phrase is composed. The PRD already planned
a lexicon layer in front of the engines.

## Decision

The client will carry a US English pronunciation lexicon, built from CMUdict, and look words up
before calling the service:

- **Source:** CMUdict, about 134,000 words in ARPAbet with stress. Its licence is BSD-style, so it
  can ship in the apps; this must be confirmed against the release used.
- **Conversion:** a build step converts it once into the codec's IPA, with a fixed ARPAbet-to-IPA
  table, primary and secondary stress placed before the stressed syllable, and NFC output. The
  result is a compact asset of roughly 1 MB gzipped.
- **Lookup:** case-insensitive, word by word, the same tokenisation as the service.
- **Words it doesn't have:** online, ask the service for the missing words; offline, mark them in
  the UI for IPA typed by hand.
- **English only.** Other languages keep using the service, or direct IPA input.

## Before it ships

Measure the converted lexicon against WikiPron US English with the M0 bake-off method
(`utils/g2p_bakeoff/`) and record the result in `decisions/evals/`. eSpeak NG scored 15.7% phone
error there.

## Alternatives considered

- **eSpeak NG compiled into the client.** Covers every eSpeak language offline, but makes the
  client GPL. Rejected in D2.
- **A neural G2P model on device.** CharsiuG2P scored 21% on English in M0 and is heavy. Not
  pursued.
- **No offline text.** Leaves the phone apps unable to compose text without a connection.

## Consequences

- English text works offline and costs nothing per request.
- The app download grows by roughly 1 MB.
- Two sources of English IPA exist: the lexicon and the server's engine. For words in both, the
  lexicon wins, so the same word converts the same way online and offline.
- Names and new words still need the service or typed IPA.
