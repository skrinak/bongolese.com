import {
  Alert,
  Box,
  Button,
  Checkbox,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Link,
  FormControl,
  FormControlLabel,
  FormHelperText,
  Grid,
  InputLabel,
  LinearProgress,
  MenuItem,
  Select,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import CloudUploadIcon from "@mui/icons-material/CloudUpload";
import { useEffect, useRef, useState } from "react";
import { ACCEPTED_AUDIO, ContributionError, contribute, contributionsAvailable, type Instrument } from "../services/contributionsClient";
import { AGREEMENT_VERSION, agreementSha256 } from "../legal/agreement";
import { ContributorAgreement } from "./ContributorAgreement";

interface FileState {
  file: File;
  progress: number;
  status: "waiting" | "uploading" | "done" | "failed";
  message?: string;
}

const MAX_MB = 25;

export function ContributeForm() {
  const available = contributionsAvailable();
  const [instruments, setInstruments] = useState<Instrument[] | null>(null);
  const [instrument, setInstrument] = useState("tabla");
  const [stroke, setStroke] = useState("");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [notes, setNotes] = useState("");
  const [consent, setConsent] = useState(false);
  const [showAgreement, setShowAgreement] = useState(false);
  const [files, setFiles] = useState<FileState[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<{ message: string; field: string | null } | null>(null);
  const [done, setDone] = useState<string | null>(null);
  const input = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (!available) return;
    const base = import.meta.env.VITE_CONTRIBUTIONS_BASE_URL?.replace(/\/$/, "") ?? "";
    fetch(`${base}/contributions/instruments`, { signal: AbortSignal.timeout(15_000) })
      .then((r) => r.json() as Promise<{ instruments: Instrument[] }>)
      .then((d) => {
        setInstruments(d.instruments);
      })
      .catch(() => {
        setError({ message: "The upload service could not be reached.", field: null });
      });
  }, [available]);

  if (!available) {
    return <Alert severity="info">Uploads are not available in this copy of the app. Use the hosted app to contribute samples.</Alert>;
  }

  const pick = (list: FileList | null): void => {
    if (!list) return;
    const next = Array.from(list).map((file): FileState => {
      if (file.size > MAX_MB * 1024 * 1024) return { file, progress: 0, status: "failed", message: `Larger than ${MAX_MB} MB` };
      return { file, progress: 0, status: "waiting" };
    });
    setFiles(next);
    setDone(null);
    setError(null);
  };

  const update = (i: number, patch: Partial<FileState>): void => {
    setFiles((prev) => prev.map((f, j) => (j === i ? { ...f, ...patch } : f)));
  };

  const submit = async (): Promise<void> => {
    setBusy(true);
    setError(null);
    setDone(null);
    let submissionId: string | undefined;
    let sent = 0;
    const sha = await agreementSha256();
    for (const [i, f] of files.entries()) {
      if (f.status === "failed" && f.message?.startsWith("Larger")) continue;
      update(i, { status: "uploading", progress: 0 });
      try {
        const meta = {
          agreementVersion: AGREEMENT_VERSION,
          agreementSha256: sha,
          instrument,
          stroke,
          take: i + 1,
          ...(name.trim() ? { contributorName: name.trim() } : {}),
          ...(email.trim() ? { contributorEmail: email.trim() } : {}),
          ...(notes.trim() ? { notes: notes.trim() } : {}),
          ...(submissionId ? { submissionId } : {}),
        };
        const result = await contribute(f.file, meta, (p) => {
          update(i, { progress: p });
        });
        submissionId = result.submissionId;
        update(i, { status: "done", progress: 1 });
        sent++;
      } catch (e) {
        const message = e instanceof ContributionError ? e.message : String(e);
        update(i, { status: "failed", message });
        if (e instanceof ContributionError && e.field) {
          setError({ message, field: e.field });
          break;
        }
      }
    }
    setBusy(false);
    if (sent > 0) setDone(`${sent} file${sent === 1 ? "" : "s"} received. Thank you! Each one will be listened to before it joins a kit.`);
  };

  const ready = consent && stroke.trim() !== "" && files.some((f) => f.status === "waiting") && !busy;
  const fieldError = (field: string): string | undefined => (error?.field === field ? error.message : undefined);

  return (
    <Stack spacing={2.5}>
      <Grid container spacing={2}>
        <Grid size={{ xs: 12, sm: 6 }}>
          <FormControl fullWidth error={Boolean(fieldError("instrument"))}>
            <InputLabel id="instrument-label">Instrument</InputLabel>
            <Select labelId="instrument-label" label="Instrument" value={instruments ? instrument : ""} onChange={(e) => {
              setInstrument(e.target.value);
            }}>
              {(instruments ?? []).map((i) => (
                <MenuItem key={i.id} value={i.id}>
                  {i.label}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>
        <Grid size={{ xs: 12, sm: 6 }}>
          <TextField
            fullWidth
            required
            label="Stroke"
            placeholder="e.g. Na (open, on the dayan)"
            value={stroke}
            onChange={(e) => {
              setStroke(e.target.value);
            }}
            error={Boolean(fieldError("stroke"))}
            helperText={fieldError("stroke") ?? "The stroke's name, or describe how it is played"}
            slotProps={{ htmlInput: { maxLength: 60 } }}
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6 }}>
          <TextField fullWidth label="Your name (optional)" value={name} onChange={(e) => {
            setName(e.target.value);
          }} helperText="For the credits" slotProps={{ htmlInput: { maxLength: 80 } }} />
        </Grid>
        <Grid size={{ xs: 12, sm: 6 }}>
          <TextField
            fullWidth
            type="email"
            label="Email (optional)"
            value={email}
            onChange={(e) => {
              setEmail(e.target.value);
            }}
            error={Boolean(fieldError("contributorEmail"))}
            helperText={fieldError("contributorEmail") ?? "Only so we can ask about your recording"}
          />
        </Grid>
        <Grid size={12}>
          <TextField fullWidth multiline minRows={2} label="Notes (optional)" value={notes} onChange={(e) => {
            setNotes(e.target.value);
          }} placeholder="Tuning, microphone, room, anything we should know" slotProps={{ htmlInput: { maxLength: 1000 } }} />
        </Grid>
      </Grid>
      <Box>
        <Button variant="outlined" startIcon={<CloudUploadIcon />} onClick={() => input.current?.click()} disabled={busy}>
          Choose audio files
        </Button>
        <input ref={input} type="file" accept={ACCEPTED_AUDIO} multiple hidden onChange={(e) => {
          pick(e.target.files);
        }} />
        <FormHelperText>One stroke per file. Several takes of the same stroke are welcome; they upload as takes 1, 2, 3… Up to {MAX_MB} MB each.</FormHelperText>
      </Box>
      {files.length > 0 && (
        <Stack spacing={1}>
          {files.map((f, i) => (
            <Box key={`${f.file.name}-${i}`}>
              <Stack direction="row" spacing={1} sx={{ justifyContent: "space-between" }}>
                <Typography variant="body2" sx={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                  Take {i + 1}: {f.file.name}
                </Typography>
                <Typography variant="caption" color={f.status === "failed" ? "error" : "text.secondary"}>
                  {f.status === "done" ? "Uploaded" : f.status === "failed" ? (f.message ?? "Failed") : f.status === "uploading" ? `${Math.round(f.progress * 100)}%` : `${(f.file.size / 1024 / 1024).toFixed(1)} MB`}
                </Typography>
              </Stack>
              <LinearProgress variant="determinate" value={f.progress * 100} color={f.status === "failed" ? "error" : f.status === "done" ? "success" : "primary"} />
            </Box>
          ))}
        </Stack>
      )}
      <FormControl error={Boolean(fieldError("consent"))}>
        <FormControlLabel
          control={<Checkbox checked={consent} onChange={(e) => {
            setConsent(e.target.checked);
          }} />}
          label={
            <>
              I have read and agree to the{" "}
              <Link
                component="button"
                type="button"
                onClick={(e) => {
                  e.preventDefault();
                  setShowAgreement(true);
                }}
              >
                Bongolese Contributor Agreement (version {AGREEMENT_VERSION})
              </Link>
              . My recordings are my own, and I dedicate them to the public domain under CC0 1.0.
            </>
          }
        />
      </FormControl>
      {error && !error.field && <Alert severity="error">{error.message}</Alert>}
      {error?.field === "consent" && <Alert severity="error">{error.message}</Alert>}
      {done && <Alert severity="success">{done}</Alert>}
      <Dialog open={showAgreement} onClose={() => {
        setShowAgreement(false);
      }} scroll="paper" maxWidth="md" fullWidth>
        <DialogTitle>Bongolese Contributor Agreement</DialogTitle>
        <DialogContent dividers>
          <ContributorAgreement hideTitle />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => {
            setShowAgreement(false);
          }}>Close</Button>
          <Button
            variant="contained"
            onClick={() => {
              setConsent(true);
              setShowAgreement(false);
            }}
          >
            I agree
          </Button>
        </DialogActions>
      </Dialog>
      <Box>
        <Button variant="contained" size="large" onClick={() => void submit()} disabled={!ready}>
          {busy ? "Uploading…" : "Contribute samples"}
        </Button>
      </Box>
    </Stack>
  );
}
