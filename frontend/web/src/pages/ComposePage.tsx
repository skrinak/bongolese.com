import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  FormControlLabel,
  Grid,
  Link,
  Paper,
  Slider,
  Stack,
  Switch,
  TextField,
  ToggleButton,
  ToggleButtonGroup,
  Typography,
} from "@mui/material";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import StopIcon from "@mui/icons-material/Stop";
import DownloadIcon from "@mui/icons-material/Download";
import HearingIcon from "@mui/icons-material/Hearing";
import TranslateIcon from "@mui/icons-material/Translate";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Link as RouterLink, useNavigate } from "react-router";
import { arrange, DEFAULT_ARRANGE, MAX_SWING } from "../audio/arrange";
import { renderArrangement } from "../audio/render";
import { encodeWav } from "../audio/wav";
import { EncodeError, encodePhrase, phraseSummary, type EncodedPhrase } from "../codec/frame";
import { timelineFor } from "../codec/timeline";
import { IpaKeyboard } from "../components/IpaKeyboard";
import { LanguagePicker } from "../components/LanguagePicker";
import { RegionLegend, StrokeGrid } from "../components/StrokeGrid";
import { TimelinePattern } from "../components/TimelinePattern";
import { TokenStrip } from "../components/TokenStrip";
import { G2pError, listG2pLanguages, textToIpa, type G2pLanguage, type G2pResponse } from "../services/g2pClient";
import { useAppState } from "../state/appContext";
import { IPA_FONT } from "../theme";

type Mode = "text" | "ipa";

export function ComposePage() {
  const { kit, kitError, player, setLoopback } = useAppState();
  const navigate = useNavigate();
  const [language, setLanguage] = useState("eng");
  const [mode, setMode] = useState<Mode>("text");
  const [text, setText] = useState("Hello, world!");
  const [ipa, setIpa] = useState("həˈloʊ ˈwɜːld");
  const [exactText, setExactText] = useState(true);
  const [bpm, setBpm] = useState(DEFAULT_ARRANGE.bpm);
  const [swing, setSwing] = useState(DEFAULT_ARRANGE.swing);
  const [g2pLanguages, setG2pLanguages] = useState<G2pLanguage[] | null>(null);
  const [g2pBusy, setG2pBusy] = useState(false);
  const [g2pError, setG2pError] = useState<string | null>(null);
  const [g2pResult, setG2pResult] = useState<G2pResponse | null>(null);
  const [playing, setPlaying] = useState(false);
  const [currentSlot, setCurrentSlot] = useState<number | null>(null);
  const [playError, setPlayError] = useState<string | null>(null);
  const ipaInput = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    listG2pLanguages(controller.signal)
      .then(setG2pLanguages)
      .catch((error: unknown) => {
        if (controller.signal.aborted) return;
        setMode("ipa");
        setG2pError(error instanceof G2pError ? error.message : "The text-to-IPA service is unavailable. Type IPA instead.");
      });
    return () => { controller.abort(); };
  }, []);

  const textLanguages = useMemo(() => (g2pLanguages ? new Set(g2pLanguages.map((l) => l.language)) : null), [g2pLanguages]);
  const textSupported = textLanguages?.has(language) ?? false;
  const languageNote = g2pLanguages?.find((l) => l.language === language)?.note;

  const convert = useCallback(async () => {
    setG2pBusy(true);
    setG2pError(null);
    try {
      const result = await textToIpa(text, language);
      setIpa(result.ipa);
      setG2pResult(result);
    } catch (error) {
      setG2pResult(null);
      setG2pError(error instanceof Error ? error.message : String(error));
    } finally {
      setG2pBusy(false);
    }
  }, [text, language]);

  const changeLanguage = (next: string): void => {
    setLanguage(next);
    setG2pResult(null);
    setG2pError(null);
    if (next === "und" || (textLanguages && !textLanguages.has(next))) setMode("ipa");
  };

  const encoded = useMemo((): { phrase: EncodedPhrase | null; error: string | null } => {
    try {
      const fill = mode === "text" && exactText && text.trim() ? text : null;
      return { phrase: encodePhrase({ ipa, language, text: fill }), error: null };
    } catch (error) {
      return { phrase: null, error: error instanceof EncodeError ? error.message : String(error) };
    }
  }, [ipa, language, mode, exactText, text]);

  const phrase = encoded.phrase;
  const arrangement = useMemo(() => {
    if (!phrase || !kit) return null;
    return arrange(phrase, { ...DEFAULT_ARRANGE, bpm, swing }, kit.strokes.map((t) => t.length), kit.clave.length);
  }, [phrase, kit, bpm, swing]);

  useEffect(() => () => player?.stop(), [player]);

  const togglePlay = (): void => {
    if (!player || !arrangement) return;
    if (playing) {
      player.stop();
      setPlaying(false);
      setCurrentSlot(null);
      return;
    }
    setPlayError(null);
    try {
      player.play(arrangement, (slot) => {
        setCurrentSlot(slot);
        if (slot === null) setPlaying(false);
      });
      setPlaying(true);
    } catch (error) {
      setPlaying(false);
      setPlayError(error instanceof Error ? error.message : String(error));
    }
  };

  const render = (): { url: string; samples: Float32Array; sampleRate: number } | null => {
    if (!arrangement || !kit) return null;
    const audio = renderArrangement(arrangement, kit);
    const url = URL.createObjectURL(new Blob([encodeWav(audio)], { type: "audio/wav" }));
    return { url, samples: audio.samples, sampleRate: audio.sampleRate };
  };

  const download = (): void => {
    const r = render();
    if (!r) return;
    const a = document.createElement("a");
    a.href = r.url;
    a.download = `bongolese-${language}.wav`;
    a.click();
    setTimeout(() => { URL.revokeObjectURL(r.url); }, 5000);
  };

  const decodeHere = (): void => {
    const r = render();
    if (!r) return;
    URL.revokeObjectURL(r.url);
    setLoopback({ audio: { sampleRate: r.sampleRate, samples: r.samples }, label: mode === "text" ? text : ipa });
    void navigate("/listen");
  };

  const insert = (symbol: string): void => {
    const el = ipaInput.current;
    const start = el?.selectionStart ?? ipa.length;
    const end = el?.selectionEnd ?? ipa.length;
    const next = ipa.slice(0, start) + symbol + ipa.slice(end);
    setIpa(next);
    requestAnimationFrame(() => {
      el?.focus();
      el?.setSelectionRange(start + symbol.length, start + symbol.length);
    });
  };

  const entry = timelineFor(language);
  const summary = phrase ? phraseSummary(phrase) : null;
  const activeToken = currentSlot !== null && phrase ? (phrase.slots[currentSlot]?.data?.tokenIndex ?? null) : null;

  return (
    <Stack spacing={3}>
      <Paper sx={{ p: { xs: 2, sm: 3 } }}>
        <Typography variant="h1" component="h1" gutterBottom>
          Text you can drum
        </Typography>
        <Typography sx={{ maxWidth: 820 }}>
          Bongolese turns what you type into a groove on drums and percussion, in the rhythm of your language. Another phone can listen to the groove and turn it back
          into your exact words.
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1.5 }}>
          <strong>1.</strong> Choose a language and type a phrase. <strong>2.</strong> Convert it to IPA and press Play. <strong>3.</strong> On another device, open
          Listen and record it, or press Decode it here.{" "}
          <Link component={RouterLink} to="/help">
            Help and contributing samples
          </Link>
        </Typography>
      </Paper>
      {kitError && <Alert severity="error">The drum kit could not be loaded: {kitError}</Alert>}
      <Grid container spacing={3}>
        <Grid size={{ xs: 12, md: 7 }}>
          <Paper sx={{ p: { xs: 2, sm: 3 } }}>
            <Stack spacing={2.5}>
              <LanguagePicker value={language} onChange={changeLanguage} textLanguages={textLanguages} />
              <ToggleButtonGroup exclusive size="small" value={mode} onChange={(_, v: Mode | null) => {
                  if (v) setMode(v);
                }} aria-label="Input type">
                <ToggleButton value="text" disabled={!textSupported}>
                  Type text
                </ToggleButton>
                <ToggleButton value="ipa">Type IPA</ToggleButton>
              </ToggleButtonGroup>
              {mode === "text" && (
                <Stack spacing={1.5}>
                  <TextField
                    label={`Text in ${entry.name}`}
                    value={text}
                    onChange={(e) => { setText(e.target.value); }}
                    multiline
                    minRows={2}
                    slotProps={{ htmlInput: { maxLength: 200 } }}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) void convert();
                    }}
                  />
                  <Stack direction="row" spacing={1.5} useFlexGap sx={{ alignItems: "center", flexWrap: "wrap" }}>
                    <Button variant="contained" startIcon={g2pBusy ? <CircularProgress size={16} color="inherit" /> : <TranslateIcon />} onClick={() => void convert()} disabled={g2pBusy || !text.trim()}>
                      Convert to IPA
                    </Button>
                    <FormControlLabel control={<Switch checked={exactText} onChange={(e) => { setExactText(e.target.checked); }} />} label="Send exact text" />
                    {g2pResult && <Chip size="small" variant="outlined" label={`${g2pResult.engine} ${g2pResult.engineVersion}`} />}
                  </Stack>
                  {languageNote && (
                    <Typography variant="caption" color="text.secondary">
                      {languageNote}
                    </Typography>
                  )}
                </Stack>
              )}
              {g2pError && <Alert severity={g2pLanguages ? "warning" : "info"}>{g2pError}</Alert>}
              <TextField
                label="IPA"
                value={ipa}
                onChange={(e) => { setIpa(e.target.value); }}
                multiline
                minRows={1}
                inputRef={ipaInput}
                helperText={mode === "text" ? "Converted from your text. You can correct it before playing." : "Type IPA or use the keyboard."}
                slotProps={{ htmlInput: { style: { fontFamily: IPA_FONT, fontSize: "1.35rem" }, spellCheck: false } }}
              />
              {encoded.error && <Alert severity="error">{encoded.error}</Alert>}
              {phrase && <TokenStrip tokens={phrase.tokens} kit={kit} activeToken={activeToken} />}
            </Stack>
          </Paper>
        </Grid>
        <Grid size={{ xs: 12, md: 5 }}>
          <Paper sx={{ p: { xs: 2, sm: 3 } }}>
            <Stack spacing={2.5}>
              <Stack direction="row" spacing={1.5} useFlexGap sx={{ flexWrap: "wrap" }}>
                <Button size="large" variant="contained" startIcon={playing ? <StopIcon /> : <PlayArrowIcon />} onClick={togglePlay} disabled={!arrangement || !player}>
                  {playing ? "Stop" : "Play"}
                </Button>
                <Button startIcon={<DownloadIcon />} onClick={download} disabled={!arrangement}>
                  WAV
                </Button>
                <Button startIcon={<HearingIcon />} onClick={decodeHere} disabled={!arrangement}>
                  Decode it
                </Button>
              </Stack>
              {playError && <Alert severity="error">Playback failed: {playError}</Alert>}
              <Typography variant="caption" color="text.secondary">
                No sound on a phone? Turn the volume up, and on iPhone turn off silent mode.
              </Typography>
              <Box>
                <Typography variant="body2" gutterBottom>
                  Tempo: {bpm} BPM
                </Typography>
                <Slider min={90} max={130} step={1} value={bpm} onChange={(_, v) => { setBpm(v); }} aria-label="Tempo" />
              </Box>
              <Box>
                <Typography variant="body2" gutterBottom>
                  Swing: {Math.round(swing * 100)}%
                </Typography>
                <Slider min={0} max={MAX_SWING} step={0.01} value={swing} onChange={(_, v) => { setSwing(v); }} aria-label="Swing" />
              </Box>
              <Stack spacing={0.75}>
                <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
                  <Typography variant="body2">Timeline:</Typography>
                  <TimelinePattern entry={entry} />
                </Stack>
                <Typography variant="caption" color="text.secondary">
                  {entry.note ?? `A ${entry.kind} ${entry.pulses}-pulse pattern for ${entry.name}.`}
                </Typography>
              </Stack>
              {summary && arrangement && (
                <Typography variant="body2" color="text.secondary">
                  {arrangement.duration.toFixed(1)} s · {summary.strokes} strokes · {summary.bytes} bytes · {phrase?.slots.at(-1)?.cycle ?? 0} cycles
                </Typography>
              )}
            </Stack>
          </Paper>
        </Grid>
      </Grid>
      {phrase && (
        <Paper sx={{ p: { xs: 2, sm: 3 } }}>
          <Stack spacing={2}>
            <Typography variant="h2">Notation</Typography>
            <RegionLegend />
            <StrokeGrid slots={phrase.slots} pulses={phrase.language.pulses} kit={kit} current={currentSlot} />
          </Stack>
        </Paper>
      )}
      {mode === "ipa" && (
        <Paper sx={{ p: { xs: 1, sm: 2 } }}>
          <Typography variant="h2" sx={{ px: 1, pb: 1 }}>
            IPA keyboard
          </Typography>
          <IpaKeyboard onInsert={insert} />
        </Paper>
      )}
    </Stack>
  );
}
