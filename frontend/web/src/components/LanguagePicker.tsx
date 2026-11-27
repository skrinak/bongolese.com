import { Box, Chip, FormControl, InputLabel, ListItemText, MenuItem, Select, Stack, Typography } from "@mui/material";
import { timelines } from "../codec/timeline";
import { TimelinePattern } from "./TimelinePattern";

interface Props {
  value: string;
  onChange: (language: string) => void;
  textLanguages: ReadonlySet<string> | null;
}

export function LanguagePicker({ value, onChange, textLanguages }: Props) {
  const entries = [...timelines()].sort((a, b) => (a.language === "und" ? 1 : b.language === "und" ? -1 : a.name.localeCompare(b.name)));
  return (
    <FormControl fullWidth>
      <InputLabel id="language-label">Language</InputLabel>
      <Select
        labelId="language-label"
        label="Language"
        value={value}
        onChange={(e) => { onChange(e.target.value); }}
        renderValue={(v) => {
          const entry = entries.find((x) => x.language === v);
          if (!entry) return v;
          return (
            <Stack direction="row" spacing={1.5} sx={{ alignItems: "center" }}>
              <span>{entry.language === "und" ? "Direct IPA (no language)" : entry.name}</span>
              <TimelinePattern entry={entry} size={8} />
            </Stack>
          );
        }}
      >
        {entries.map((e) => (
          <MenuItem key={e.language} value={e.language}>
            <ListItemText
              primary={e.language === "und" ? "Direct IPA (no language)" : e.name}
              secondary={
                <Box component="span" sx={{ display: "flex", gap: 1, alignItems: "center", flexWrap: "wrap" }}>
                  <TimelinePattern entry={e} size={7} />
                  <Typography component="span" variant="caption">
                    {e.pulses}-pulse · {e.kind === "traditional" ? (e.origin ?? "traditional") : e.kind}
                  </Typography>
                </Box>
              }
            />
            {textLanguages && e.language !== "und" && (
              <Chip size="small" variant="outlined" label={textLanguages.has(e.language) ? "Text" : "IPA only"} sx={{ ml: 1 }} />
            )}
          </MenuItem>
        ))}
      </Select>
    </FormControl>
  );
}
