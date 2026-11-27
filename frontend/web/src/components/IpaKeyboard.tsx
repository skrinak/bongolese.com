import { Accordion, AccordionDetails, AccordionSummary, Box, Button, Tooltip, Typography } from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import { allSymbols, type SymbolInfo } from "../codec/symbols";
import { IPA_FONT } from "../theme";

const COMBINING = /\p{M}/u;

function display(s: SymbolInfo): string {
  if (s.ipa === " ") return "␣";
  return COMBINING.test(s.ipa) ? `◌${s.ipa}` : s.ipa;
}

export function IpaKeyboard({ onInsert }: { onInsert: (text: string) => void }) {
  const groups = new Map<string, SymbolInfo[]>();
  for (const s of allSymbols()) groups.set(s.group, [...(groups.get(s.group) ?? []), s]);
  return (
    <Box>
      {[...groups.entries()].map(([group, symbols], i) => (
        <Accordion key={group} disableGutters defaultExpanded={i < 2 || group.includes("vowels")} elevation={0}>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Typography variant="body2" sx={{ fontWeight: 600, textTransform: "capitalize" }}>
              {group}
            </Typography>
          </AccordionSummary>
          <AccordionDetails sx={{ display: "flex", flexWrap: "wrap", gap: 0.5, pt: 0 }}>
            {symbols.map((s) => (
              <Tooltip key={s.byte} title={s.name}>
                <Button
                  size="small"
                  variant="outlined"
                  onClick={() => { onInsert(s.ipa); }}
                  sx={{ minWidth: 40, px: 1, fontFamily: IPA_FONT, fontSize: "1.1rem", textTransform: "none", lineHeight: 1.4 }}
                  aria-label={s.name}
                >
                  {display(s)}
                </Button>
              </Tooltip>
            ))}
          </AccordionDetails>
        </Accordion>
      ))}
    </Box>
  );
}
