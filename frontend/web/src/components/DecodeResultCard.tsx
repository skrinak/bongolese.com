import { Alert, AlertTitle, Box, Chip, Paper, Stack, Typography } from "@mui/material";
import type { AnalysisSummary } from "../audio/analysis.worker";
import { IPA_FONT } from "../theme";
import { TimelinePattern } from "./TimelinePattern";

const STAGE_HELP: Record<string, string> = {
  timeline: "No language rhythm was recognised. Check that the whole phrase was captured, from the first clave.",
  call: "The opening call was not recognised, so the phrase start is uncertain. Record from the very beginning, closer to the speaker.",
  header: "The header was too damaged to read. Try again closer to the speaker, in a quieter room.",
  language: "The rhythm and the header disagree about the language, so nothing is shown rather than a guess.",
  payload: "Too many strokes were misheard for error correction to repair. Try a quieter room, a louder playback, or a slower tempo.",
  checksum: "Error correction produced a result the checksum rejected, so it is not shown.",
};

export function DecodeResultCard({ summary }: { summary: AnalysisSummary }) {
  const d = summary.decode;
  const bpm = summary.pulseSeconds ? Math.round(60 / summary.pulseSeconds / 4) : null;
  return (
    <Stack spacing={2}>
      {summary.error ? (
        <Alert severity="error">
          <AlertTitle>Decoding failed</AlertTitle>
          {summary.error}
        </Alert>
      ) : summary.failure ? (
        <Alert severity="warning">
          <AlertTitle>No phrase found</AlertTitle>
          {summary.failure}
        </Alert>
      ) : d && d.ok ? (
        <Paper sx={{ p: { xs: 2, sm: 3 } }}>
          <Stack spacing={1.5}>
            <Stack direction="row" spacing={1.5} useFlexGap sx={{ alignItems: "center", flexWrap: "wrap" }}>
              <Chip color="success" label="Decoded and verified" />
              <Typography variant="body2" color="text.secondary">
                {d.language.language === "und" ? "Direct IPA" : d.language.name}
              </Typography>
              <TimelinePattern entry={d.language} size={8} />
            </Stack>
            {d.text !== null && (
              <Typography variant="h1" component="p" sx={{ wordBreak: "break-word" }}>
                {d.text}
              </Typography>
            )}
            <Typography sx={{ fontFamily: IPA_FONT, fontSize: d.text === null ? "2rem" : "1.3rem" }} color={d.text === null ? "text.primary" : "text.secondary"}>
              /{d.ipa}/
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {d.corrected === 0 && d.erasures === 0
                ? "Every stroke was heard correctly."
                : `Error correction repaired ${d.corrected} byte${d.corrected === 1 ? "" : "s"}${d.erasures ? `, including ${d.erasures} missing` : ""}.`}
              {d.text === null ? " This phrase carried phonemes only, without an exact-text section." : ""}
            </Typography>
          </Stack>
        </Paper>
      ) : d ? (
        <Alert severity="error">
          <AlertTitle>Could not decode</AlertTitle>
          {d.message} {STAGE_HELP[d.stage] ?? ""}
        </Alert>
      ) : null}
      <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap" }}>
        <Chip size="small" variant="outlined" label={`${summary.seconds.toFixed(1)} s of audio`} />
        <Chip size="small" variant="outlined" label={`${summary.hits} hits detected`} />
        {bpm !== null && <Chip size="small" variant="outlined" label={`${bpm} BPM`} />}
        {d && <Chip size="small" variant="outlined" label={`Call ${d.callMatches}/16`} />}
        {summary.calibrated && <Chip size="small" variant="outlined" label="Calibrated from the call" />}
        {d && !d.ok && d.candidates.length > 0 && (
          <Chip size="small" variant="outlined" label={`Closest rhythms: ${d.candidates.map((c) => c.language.name).join(", ")}`} />
        )}
      </Box>
    </Stack>
  );
}
