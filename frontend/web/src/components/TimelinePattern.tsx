import { Box, Tooltip } from "@mui/material";
import type { TimelineEntry } from "../codec/timeline";

export function TimelinePattern({ entry, size = 10 }: { entry: TimelineEntry; size?: number }) {
  return (
    <Tooltip title={`${entry.pulses}-pulse cycle: ${entry.pattern}`}>
      <Box component="span" aria-label={`Timeline ${entry.pattern}`} sx={{ display: "inline-flex", gap: "3px", alignItems: "center" }}>
        {Array.from(entry.pattern).map((c, i) => (
          <Box
            key={i}
            component="span"
            sx={{
              width: size,
              height: size,
              borderRadius: "50%",
              bgcolor: c === "x" ? "primary.main" : "transparent",
              border: 1.5,
              borderColor: c === "x" ? "primary.main" : "divider",
            }}
          />
        ))}
      </Box>
    </Tooltip>
  );
}
