import { Box, Stack, Tooltip, Typography } from "@mui/material";
import type { IpaToken } from "../codec/symbols";
import type { Kit } from "../audio/kit";
import { IPA_FONT, STROKE_COLORS } from "../theme";

function Dot({ stroke, kit }: { stroke: number; kit: Kit | null }) {
  return (
    <Tooltip title={kit?.manifest.strokes[stroke]?.label ?? `Stroke ${stroke}`}>
      <Box component="span" sx={{ width: 9, height: 9, borderRadius: "50%", bgcolor: STROKE_COLORS[stroke], display: "inline-block" }} />
    </Tooltip>
  );
}

export function TokenStrip({ tokens, kit, activeToken }: { tokens: IpaToken[]; kit: Kit | null; activeToken: number | null }) {
  return (
    <Box sx={{ display: "flex", flexWrap: "wrap", gap: 0.75 }}>
      {tokens.map((t, i) => {
        const isSpace = t.bytes[0] === 0 && t.bytes.length === 1;
        const label = t.symbol ? t.symbol.name : `Not in the symbol table (U+${(t.text.codePointAt(0) ?? 0).toString(16).toUpperCase().padStart(4, "0")}); sent as an escape`;
        return (
          <Tooltip key={i} title={isSpace ? "Word boundary: played as two rests" : label}>
            <Stack
              sx={{
                alignItems: "center",
                px: 0.75,
                py: 0.5,
                minWidth: 30,
                border: 1,
                borderRadius: 1.5,
                borderColor: activeToken === i ? "primary.main" : t.symbol ? "divider" : "warning.main",
                bgcolor: activeToken === i ? "action.selected" : "transparent",
                transition: "background-color 80ms",
              }}
            >
              <Typography sx={{ fontFamily: IPA_FONT, fontSize: "1.25rem", lineHeight: 1.2 }}>{isSpace ? "␣" : /\p{M}/u.test(t.text) ? `◌${t.text}` : t.text}</Typography>
              <Stack direction="row" spacing={0.4} sx={{ mt: 0.25, minHeight: 9 }}>
                {isSpace
                  ? null
                  : t.bytes.flatMap((b, j) => [<Dot key={`${j}h`} stroke={(b >> 4) & 15} kit={kit} />, <Dot key={`${j}l`} stroke={b & 15} kit={kit} />])}
              </Stack>
            </Stack>
          </Tooltip>
        );
      })}
    </Box>
  );
}
