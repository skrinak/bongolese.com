import { Alert, Box, Button, CircularProgress, LinearProgress, Paper, Stack, Typography } from "@mui/material";
import MicIcon from "@mui/icons-material/Mic";
import StopIcon from "@mui/icons-material/Stop";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import ReplayIcon from "@mui/icons-material/Replay";
import { useEffect, useRef, useState } from "react";
import type { AnalysisSummary } from "../audio/analysis.worker";
import { CaptureError, DECODABLE_AUDIO, decodeAudioFile, startCapture, type CaptureSession, type ProcessingReport } from "../audio/capture";
import { decodeAudio } from "../audio/decoderClient";
import { encodeWav, type PcmAudio } from "../audio/wav";
import { DecodeResultCard } from "../components/DecodeResultCard";
import { useAppState } from "../state/appContext";

function processingWarning(report: ProcessingReport | null): string | null {
  if (!report) return null;
  const on = [
    report.echoCancellation ? "echo cancellation" : null,
    report.noiseSuppression ? "noise suppression" : null,
    report.autoGainControl ? "automatic gain control" : null,
  ].filter((x): x is string => x !== null);
  return on.length > 0 ? `This browser kept ${on.join(", ")} switched on. That can damage the drum sounds; the mobile apps capture without it.` : null;
}

interface Playback {
  url: string;
  label: string;
}

function wavUrl(audio: PcmAudio): string {
  return URL.createObjectURL(new Blob([encodeWav(audio)], { type: "audio/wav" }));
}

export function ListenPage() {
  const { loopback } = useAppState();
  const [session, setSession] = useState<CaptureSession | null>(null);
  const [level, setLevel] = useState(0);
  const [elapsed, setElapsed] = useState(0);
  const [report, setReport] = useState<ProcessingReport | null>(null);
  const [busy, setBusy] = useState(false);
  const [summary, setSummary] = useState<AnalysisSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [playback, setPlayback] = useState<Playback | null>(null);
  const fileInput = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (!playback) return;
    const { url } = playback;
    return () => { URL.revokeObjectURL(url); };
  }, [playback]);

  useEffect(() => {
    if (!session) return;
    const id = setInterval(() => {
      setLevel(session.level());
      setElapsed(session.seconds());
    }, 80);
    return () => { clearInterval(id); };
  }, [session]);

  const run = async (audio: PcmAudio): Promise<void> => {
    setBusy(true);
    setSummary(null);
    setError(null);
    try {
      setSummary(await decodeAudio(audio));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  };

  const toggleRecording = async (): Promise<void> => {
    if (session) {
      setSession(null);
      const audio = await session.stop();
      setPlayback({ url: wavUrl(audio), label: "Your recording" });
      await run(audio);
      return;
    }
    setError(null);
    setSummary(null);
    try {
      const s = await startCapture();
      setReport(s.report);
      setSession(s);
    } catch (e) {
      setError(e instanceof CaptureError ? e.message : String(e));
    }
  };

  const onFile = async (file: File | undefined): Promise<void> => {
    if (!file) return;
    setPlayback({ url: URL.createObjectURL(file), label: file.name });
    try {
      await run(await decodeAudioFile(file));
    } catch {
      setError("That file could not be read as audio.");
    }
  };

  const warning = processingWarning(report);

  return (
    <Stack spacing={3} sx={{ maxWidth: 820, mx: "auto" }}>
      <Paper sx={{ p: { xs: 2, sm: 3 } }}>
        <Stack spacing={2}>
          <Typography variant="h2">Decode a phrase</Typography>
          <Typography variant="body2" color="text.secondary">
            Record a phrase playing from another device, or open an audio file. Start recording before the first clave and stop after the last one.
          </Typography>
          <Stack direction="row" spacing={1.5} useFlexGap sx={{ flexWrap: "wrap" }}>
            <Button size="large" variant="contained" color={session ? "error" : "primary"} startIcon={session ? <StopIcon /> : <MicIcon />} onClick={() => void toggleRecording()} disabled={busy}>
              {session ? "Stop and decode" : "Record"}
            </Button>
            <Button startIcon={<UploadFileIcon />} onClick={() => fileInput.current?.click()} disabled={busy || session !== null}>
              Open audio file
            </Button>
            {loopback && (
              <Button startIcon={<ReplayIcon />} onClick={() => { setPlayback({ url: wavUrl(loopback.audio), label: loopback.label }); void run(loopback.audio); }} disabled={busy || session !== null}>
                Decode the phrase from Compose
              </Button>
            )}
            <input ref={fileInput} type="file" accept={DECODABLE_AUDIO} hidden onChange={(e) => { void onFile(e.target.files?.[0]); e.target.value = ""; }} />
          </Stack>
          {session && (
            <Box>
              <Typography variant="caption" color="text.secondary">
                Recording · {elapsed.toFixed(1)} s
              </Typography>
              <LinearProgress variant="determinate" value={Math.min(100, level * 140)} sx={{ height: 8, borderRadius: 4 }} />
            </Box>
          )}
          {playback && !session && (
            <Box>
              <Typography variant="caption" color="text.secondary" noWrap component="div">
                {playback.label}
              </Typography>
              <Box component="audio" controls preload="metadata" src={playback.url} sx={{ width: "100%", display: "block" }} />
            </Box>
          )}
          {warning && <Alert severity="info">{warning}</Alert>}
          {error && <Alert severity="error">{error}</Alert>}
          {busy && (
            <Stack direction="row" spacing={1.5} sx={{ alignItems: "center" }}>
              <CircularProgress size={20} />
              <Typography variant="body2">Listening for the timeline, the call and every stroke…</Typography>
            </Stack>
          )}
        </Stack>
      </Paper>
      {summary && <DecodeResultCard summary={summary} />}
      <Alert severity="info" variant="outlined">
        Decoding from a file or a digital copy is exact. Decoding through the air uses a simple matcher calibrated from each phrase's opening call; the trained over-the-air classifier is milestone M3.
      </Alert>
    </Stack>
  );
}
