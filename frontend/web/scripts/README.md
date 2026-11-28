# `frontend/web/scripts/` — command-line tools built on the app's own code

| Script | Purpose |
|---|---|
| `render-phrase.ts` | Render a phrase to WAV with the real codec, kit and arranger, then decode the result and refuse to write it unless it decodes back to the exact text. `npm run render-phrase -- --help` |

These scripts import from `src/`, so they always match what the app does.
