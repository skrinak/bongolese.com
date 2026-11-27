# D3 — Web and native apps from the start

> **Status:** Proposed

Chosen by the project owner on 2026-11-27. The native approach below was proposed alongside it and
still needs the owner's agreement. Not yet executed.

## Context

Decoding depends on capturing percussion without the voice processing browsers apply to the
microphone. M0 spike S3 found that Firefox honours requests to turn echo cancellation, noise
suppression and gain control off. Chrome had open reports of processing still applied with all
three set to false, and no current source covered Safari or iOS. A web-only release would have
staked phone decoding on behaviour nobody had confirmed.

## Decision

The first release shipped as a web app (installable PWA) **and** as iOS and Android apps.

Proposed approach for the native apps: wrap the same TypeScript, React and MUI v9 client in
**Capacitor**, and add one native plugin per platform for raw audio capture:

- iOS: an `AVAudioSession` in measurement mode, which turns off voice processing. **[verify]**
- Android: the `UNPROCESSED` audio source where the device reports support for it, with a
  fallback to `VOICE_RECOGNITION`. **[verify]**

Playback, the codec and the classifier stayed shared TypeScript.

## Alternatives considered

- **Web first, native only if needed.** Half the client work, but phone decoding would depend
  on browser behaviour M0 could not confirm. Rejected by the owner.
- **React Native.** MUI does not run on React Native, so the interface would have been built
  twice. This conflicts with the MUI v9 record.
- **Fully native Swift and Kotlin apps.** Most control over audio, but three separate clients
  to build and keep in step.

## Consequences

- Raw microphone capture on phones no longer depended on browser behaviour.
- Client work grew. App-store accounts, signing and review joined the release path, and those
  are user-owned tasks.
- M2 gained the native shells and M3 the native capture plugins.
- The hardware channel test had to run through both the browser and the native capture path, to
  measure what the native path buys.
