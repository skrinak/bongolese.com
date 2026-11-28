# `docs/media/` — media for the Wikipedia article, ready for Wikimedia Commons

Files used by [`../Bongolese (Wikipedia draft).wiki`](../Bongolese%20(Wikipedia%20draft).wiki). Each
one has a `.commons.wiki` description page to paste into the Commons upload form. Upload them under
exactly these filenames, because the article refers to them by name.

| File | What it is | How it was made |
|---|---|---|
| `Bongolese - Shall I compare thee to a summer's day.flac` | The first line of Shakespeare's Sonnet 18 played in Bongolese (English timeline, 112 BPM, swing 8%, exact text included). 69.8 s, 44.1 kHz mono, lossless | `cd frontend/web && npm run render-phrase -- --text "Shall I compare thee to a summer’s day?" --language eng --out <file>.wav`, then `ffmpeg -i <file>.wav -c:a flac -compression_level 8 <file>.flac` |
| `Bongolese notation - Shall I compare thee to a summer's day.png` | The app's Notation panel for the same phrase | Screenshot of the Compose page at https://bongolese.com |

## Checks before uploading

- **The FLAC must decode.** Convert it back to WAV (`ffmpeg -i <file>.flac -c:a pcm_s16le out.wav`),
  then run `npm run render-phrase -- --verify out.wav`. The result must be the exact text.
- **The notation must match the audio.** Both were made from IPA `ʃˈæl ˈaɪ kəmpˈɛɹ ðˈiː tˈuː ˈeɪ
  sˈʌmɚz dˈeɪ` (eSpeak NG 1.52.0). The screenshot's header row (`0 1`, `0 1`, `1 4`, `2 A`, `2 9`)
  gives codec version 1, the language check for English, 42 phoneme bytes and 41 text bytes.
- **Keep the format lossless.** Commons accepts FLAC. A lossy format such as MP3 blurs the strokes
  and may stop the recording decoding.
- **Licence:** CC0 1.0. The text is public domain (1609), the drum samples are CC0 (VCSL), and the
  rendering and screenshot are dedicated to the public domain.
