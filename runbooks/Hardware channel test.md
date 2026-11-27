# Hardware channel test

Measures what a real speaker, room and microphone do to Bongolese strokes: the frequency response of
the whole path, how often each candidate stroke is confused with another, and whether the clave
timeline is still detected. It is the real-world check on the simulated results in
`decisions/evals/` (`*-stroke-separability-kit.md`, the run that includes the drum-kit sounds). Run it once per device pair; each run writes its
own dated scorecard to `decisions/evals/`.

The test file is about 4 minutes: a start marker, a sine sweep, every candidate stroke (hand
percussion and drum kit, with masking kit sounds choked as the app will play them) four times, a
phrase over a son clave, and an end marker.

## Preconditions

1. **Tooling installed.** From the repository root, `uv --version` and `ffmpeg -version` both print
   a version.
2. **Samples fetched**, including the drum kit. `ls "scratch/vcsl/Membranophones/Struck Membranophones"`
   lists `Bass Drum 1` and `Tom 1`. If not:

   ```bash
   uv run --project utils/strokelab python -m strokelab.fetch
   ```

3. **Kit experiment results present** (so the file uses the selected and kit-led stroke sets).
   `grep -c kit_sets scratch/strokelab/results.json` prints `1`. If not, run
   `uv run --project utils/strokelab python -m strokelab.experiment --kit` (about 25–35 minutes).
   Without it the test still works, but it covers hand percussion only and the per-set rows are
   missing from the scorecard.
4. **A quiet room** for the first run, with no fan or music. Note anything audible.
5. **Two devices:** one plays (the "speaker" device) and one records (the "microphone" device).
   Start with laptop speaker → phone microphone, then phone speaker → laptop microphone.

## Steps

1. **Render the test file.**

   ```bash
   uv run --project utils/strokelab python -m strokelab.hwkit render
   ```

   Expected output ends with
   `wrote …/scratch/strokelab/hwtest/bongolese-hwtest.wav (… s, … strokes x 4 reps, phrase set kit12) and …/bongolese-hwtest.json`.
   The phrase uses the kit-led 12-stroke set; `--phrase-set set12` (or `set16`, `kit8`, …) picks
   another selected set.
   The `.json` manifest must stay next to the `.wav`; the analysis needs both, from the same render.

2. **Check the tooling against a simulated recording.**

   ```bash
   uv run --project utils/strokelab python -m strokelab.hwkit selftest
   ```

   Expected: the last line is `selftest OK (…, expected drift about +100 ppm)` and an earlier line
   reads `drift +100 ppm`. The self-test re-renders the same file as step 1 (same seed and
   settings), so the test file is ready to play afterwards.

3. **Set up the recording device.**

   - **iPhone, Voice Memos:** Settings → Apps → Voice Memos → Audio Quality → **Lossless**. Leave
     "Enhance Recording" off. Turn on Do Not Disturb so no notification sound lands in the
     recording.
   - **Android:** use a recorder app that offers an uncompressed (WAV) or high-bitrate mode and lets
     you turn off noise suppression. Many built-in recorders apply noise suppression and automatic
     gain that cannot be disabled; record which app you used.
   - **Mac:** in Control Center → Mic Mode, choose **Standard**, not Voice Isolation or Wide
     Spectrum. List input devices with:

     ```bash
     ffmpeg -f avfoundation -list_devices true -i ""
     ```

     The built-in microphone is usually `[0] MacBook Pro Microphone`.

4. **Place the devices** 50 cm apart on a table, the recording device's microphone facing the
   playing device's speaker. Set the playback volume to about 70%: loud, but not distorting.

5. **Run A: laptop speaker → phone microphone.**

   1. Start the phone recording.
   2. On the laptop, play the file:

      ```bash
      afplay scratch/strokelab/hwtest/bongolese-hwtest.wav
      ```

   3. Wait two seconds after playback ends, then stop the recording.
   4. Move the recording to the laptop (AirDrop or a cable) into `scratch/strokelab/hwtest/recordings/`.

6. **Run B: phone speaker → laptop microphone.**

   1. Copy `scratch/strokelab/hwtest/bongolese-hwtest.wav` to the phone (AirDrop it into the Files
      app). Use the phone's built-in speaker; never Bluetooth.
   2. Start recording on the laptop (`0` is the input index from step 3):

      ```bash
      mkdir -p scratch/strokelab/hwtest/recordings
      ffmpeg -f avfoundation -i ":0" -ac 1 -ar 44100 scratch/strokelab/hwtest/recordings/phone-to-laptop.wav
      ```

   3. Play the file on the phone. Two seconds after it ends, press `q` in the terminal to stop
      ffmpeg.

7. **Analyse each recording.** Give every device pair a label you will recognise later:

   ```bash
   uv run --project utils/strokelab python -m strokelab.hwkit analyse \
     --recording "scratch/strokelab/hwtest/recordings/<file>" \
     --device "<speaker device> to <microphone device>, quiet room, 50 cm"
   ```

   Voice Memos `.m4a` files work as they are; ffmpeg converts them.

8. **Optional runs** that make the evidence much stronger, each analysed the same way: phone to
   phone; 1 m and 2 m apart; a noisy room (a café, or a TV at conversation level).

## Verification

The analysis fails loudly, with `could not find both sync markers`, if the recording missed the
start or end of the file. A run is good when its scorecard shows:

- **Clock drift** within ±200 ppm. Larger means the wrong manifest, or a file that was re-encoded
  at a different speed.
- **Stroke-to-noise ratio** above 20 dB. Below that, the room was too noisy or the volume too low
  for a baseline.
- **The frequency-response row** falls off at the low end and stays near 0 dB between 1 and 4 kHz.
  A response that is flat down to 50 Hz means the recording did not travel through the air, for
  example a file copied back digitally.

Commit the scorecards in `decisions/evals/`. The recordings stay in `scratch/`, where they can be
deleted.

## Rollback

Nothing is changed outside `scratch/` and `decisions/evals/`. To discard a bad run, delete its
scorecard before committing. Never edit a scorecard by hand; re-run the analysis instead, which
writes a new dated file.

## Gotchas

- **Re-rendering after a new experiment run invalidates old recordings.** The manifest and the WAV
  must come from the same render, and the stroke list changes when `results.json` changes. Analyse
  your recordings before re-running the experiment and rendering again.
- **Voice Memos defaults to compressed audio.** Without the Lossless setting the recording is AAC,
  which is still usable but measures the codec as well as the hardware.
- **Mac mic modes.** Voice Isolation suppresses exactly the percussive transients being measured.
  Check Control Center before every run on a Mac; it can switch back.
- **Bluetooth speakers and headphones** add codec processing and latency. Test built-in speakers
  first; test Bluetooth separately and label it.
- **Kicks and low toms are mostly below 500 Hz**, which phone speakers barely reproduce. Expect
  them to be the weakest strokes on phone-speaker runs; that is the measurement, not a fault.
- **Phone speakers can distort at full volume.** Distortion shows up as false confusions. If the
  scorecard is much worse than expected, repeat at 50% volume.
- **This is not the browser capture path.** Browsers add their own echo cancellation, noise
  suppression and gain control unless asked not to. The browser test belongs to M3; this test
  measures the acoustics alone.
