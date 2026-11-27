import { Alert, Box, Button, Chip, Grid, Paper, Stack, Typography } from "@mui/material";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import { useAppState } from "../state/appContext";
import { STROKE_COLORS } from "../theme";

export function KitPage() {
  const { kit, player } = useAppState();
  if (!kit) return <Typography>Loading the kit…</Typography>;
  const { manifest } = kit;
  return (
    <Stack spacing={3}>
      <Box>
        <Typography variant="h1" gutterBottom>
          The kit
        </Typography>
        <Typography color="text.secondary" sx={{ maxWidth: 760 }}>
          Sixteen strokes carry the data. Each IPA symbol is two strokes: the first follows how the sound is made, the second where. The claves are reserved for each
          language's rhythm. All sounds come from the Versilian Community Sample Library, which is public domain (CC0).
        </Typography>
      </Box>
      <Alert severity="info">
        This kit is provisional: it was chosen in simulation (kit v{manifest.version}). Listen to every stroke and note any that sound wrong for the kit.
      </Alert>
      <Grid container spacing={2}>
        {manifest.strokes.map((s) => (
          <Grid key={s.index} size={{ xs: 12, sm: 6, md: 4, lg: 3 }}>
            <Paper sx={{ p: 2, height: "100%" }}>
              <Stack spacing={1}>
                <Stack direction="row" spacing={1} sx={{ alignItems: "center" }}>
                  <Box sx={{ width: 28, height: 28, borderRadius: 1, bgcolor: STROKE_COLORS[s.index], color: "#fff", fontWeight: 700, display: "grid", placeItems: "center" }}>
                    {s.index.toString(16).toUpperCase()}
                  </Box>
                  <Typography variant="h3" component="h2">
                    {s.label}
                  </Typography>
                </Stack>
                <Stack direction="row" spacing={1} useFlexGap sx={{ flexWrap: "wrap" }}>
                  <Chip size="small" label={s.family} />
                  {s.choked && <Chip size="small" variant="outlined" label="choked" />}
                </Stack>
                <Typography variant="body2" color="text.secondary">
                  First stroke of {s.role}
                </Typography>
                <Stack direction="row" spacing={0.5} useFlexGap sx={{ flexWrap: "wrap" }}>
                  {s.takes.map((t, i) => (
                    <Button key={t.file} size="small" variant="outlined" startIcon={<PlayArrowIcon />} onClick={() => void player?.playSound(s.index, i)}>
                      Take {i + 1}
                    </Button>
                  ))}
                </Stack>
              </Stack>
            </Paper>
          </Grid>
        ))}
        <Grid size={{ xs: 12, sm: 6, md: 4, lg: 3 }}>
          <Paper sx={{ p: 2, height: "100%" }}>
            <Stack spacing={1}>
              <Typography variant="h3" component="h2">
                {manifest.timeline.label}
              </Typography>
              <Chip size="small" label="timeline only" sx={{ alignSelf: "flex-start" }} />
              <Typography variant="body2" color="text.secondary">
                Plays the language's rhythm and never carries data.
              </Typography>
              <Stack direction="row" spacing={0.5} useFlexGap sx={{ flexWrap: "wrap" }}>
                {manifest.timeline.takes.map((t, i) => (
                  <Button key={t.file} size="small" variant="outlined" startIcon={<PlayArrowIcon />} onClick={() => void player?.playSound("clave", i)}>
                    Take {i + 1}
                  </Button>
                ))}
              </Stack>
            </Stack>
          </Paper>
        </Grid>
      </Grid>
    </Stack>
  );
}
