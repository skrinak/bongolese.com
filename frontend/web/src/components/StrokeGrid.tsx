import { Box, Stack, Tooltip, Typography } from "@mui/material";
import { memo } from "react";
import type { Region, Slot, SlotObservation } from "../codec/frame";
import type { Kit } from "../audio/kit";
import { REGION_COLORS, REGION_LABELS, STROKE_COLORS } from "../theme";

interface Props {
  slots: readonly Slot[];
  pulses: number;
  kit: Kit | null;
  current: number | null;
  observed?: readonly SlotObservation[] | null;
}

const CELL = 22;

function cellTitle(slot: Slot, kit: Kit | null, observed: SlotObservation | undefined): string {
  const where = `Cycle ${slot.cycle + 1}, pulse ${slot.pulse + 1}`;
  if (slot.kind === "clave") return `${where}: clave (timeline)`;
  const expected = slot.data?.stroke;
  const name = expected === null || expected === undefined ? "rest" : (kit?.manifest.strokes[expected]?.label ?? `stroke ${expected}`);
  const region = slot.data ? REGION_LABELS[slot.data.region] : "padding";
  let heard = "";
  if (observed) {
    const o = observed.kind === "stroke" ? (kit?.manifest.strokes[observed.stroke ?? 0]?.label ?? "stroke") : observed.kind;
    heard = ` · heard: ${o}`;
  }
  return `${where}: ${name} (${region})${heard}`;
}

function GridCell({ slot, kit, active, observed }: { slot: Slot; kit: Kit | null; active: boolean; observed: SlotObservation | undefined }) {
  const stroke = slot.data?.stroke;
  const region: Region | null = slot.data?.region ?? null;
  const mismatch =
    observed !== undefined &&
    (slot.kind === "clave"
      ? observed.kind !== "clave"
      : stroke === null || stroke === undefined
        ? observed.kind !== "rest"
        : observed.kind !== "stroke" || observed.stroke !== stroke);
  return (
    <Tooltip title={cellTitle(slot, kit, observed)} disableInteractive>
      <Box
        sx={{
          width: CELL,
          height: CELL,
          flex: "none",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          borderRadius: 1,
          borderBottom: 3,
          borderBottomColor: region ? REGION_COLORS[region] : "transparent",
          outline: active ? "2px solid" : mismatch ? "2px dashed" : "none",
          outlineColor: active ? "primary.main" : "error.main",
          bgcolor: slot.kind === "clave" ? "action.hover" : "transparent",
        }}
      >
        {slot.kind === "clave" ? (
          <Box sx={{ width: 10, height: 10, borderRadius: "50%", border: 2, borderColor: "text.primary" }} />
        ) : stroke === null || stroke === undefined ? (
          <Box sx={{ width: 4, height: 4, borderRadius: "50%", bgcolor: "divider" }} />
        ) : (
          <Box
            sx={{
              width: 16,
              height: 16,
              borderRadius: 0.75,
              bgcolor: STROKE_COLORS[stroke],
              color: "#fff",
              fontSize: 10,
              fontWeight: 700,
              lineHeight: "16px",
              textAlign: "center",
            }}
          >
            {stroke.toString(16).toUpperCase()}
          </Box>
        )}
      </Box>
    </Tooltip>
  );
}

function StrokeGridInner({ slots, pulses, kit, current, observed }: Props) {
  const cycles: Slot[][] = [];
  for (const s of slots) (cycles[s.cycle] ??= []).push(s);
  return (
    <Box sx={{ overflowX: "auto", pb: 1 }}>
      <Stack spacing={0.5} sx={{ minWidth: pulses * (CELL + 3) + 48 }}>
        {cycles.map((row, c) => (
          <Stack key={c} direction="row" spacing="3px" sx={{ alignItems: "center" }}>
            <Typography variant="caption" color="text.secondary" sx={{ width: 40, flex: "none", textAlign: "right", pr: 1 }}>
              {c === 0 ? "count" : c === cycles.length - 1 ? "end" : c}
            </Typography>
            {row.map((slot) => (
              <GridCell key={slot.index} slot={slot} kit={kit} active={current === slot.index} observed={observed?.[slot.index]} />
            ))}
          </Stack>
        ))}
      </Stack>
    </Box>
  );
}

export const StrokeGrid = memo(StrokeGridInner);

export function RegionLegend() {
  return (
    <Stack direction="row" spacing={2} useFlexGap sx={{ flexWrap: "wrap" }}>
      <Stack direction="row" spacing={0.75} sx={{ alignItems: "center" }}>
        <Box sx={{ width: 10, height: 10, borderRadius: "50%", border: 2, borderColor: "text.primary" }} />
        <Typography variant="caption">Clave (language timeline)</Typography>
      </Stack>
      {(Object.keys(REGION_COLORS) as Region[]).map((r) => (
        <Stack key={r} direction="row" spacing={0.75} sx={{ alignItems: "center" }}>
          <Box sx={{ width: 14, height: 3, bgcolor: REGION_COLORS[r] }} />
          <Typography variant="caption">{REGION_LABELS[r]}</Typography>
        </Stack>
      ))}
    </Stack>
  );
}
