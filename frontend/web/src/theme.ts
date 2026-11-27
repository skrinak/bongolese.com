import { createTheme } from "@mui/material/styles";
import type { Region } from "./codec/frame";

export const theme = createTheme({
  cssVariables: { colorSchemeSelector: "class" },
  colorSchemes: {
    light: {
      palette: {
        primary: { main: "#b4532a" },
        secondary: { main: "#2f6f73" },
        background: { default: "#f6f1ea", paper: "#fffdf9" },
      },
    },
    dark: {
      palette: {
        primary: { main: "#e8a33d" },
        secondary: { main: "#6fb7b3" },
        background: { default: "#13161d", paper: "#1b1f2a" },
      },
    },
  },
  shape: { borderRadius: 10 },
  typography: {
    fontFamily: '"Inter", system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif',
    h1: { fontSize: "2rem", fontWeight: 700 },
    h2: { fontSize: "1.35rem", fontWeight: 650 },
    h3: { fontSize: "1.1rem", fontWeight: 650 },
  },
  components: {
    MuiButton: { defaultProps: { disableElevation: true } },
    MuiPaper: { defaultProps: { variant: "outlined" } },
  },
});

export const IPA_FONT = '"Charis SIL", "Doulos SIL", "Gentium Plus", "Noto Sans", "Segoe UI", system-ui, sans-serif';

export const STROKE_COLORS: readonly string[] = [
  "#c0392b",
  "#e15b3a",
  "#a0522d",
  "#8e5a3c",
  "#d4a017",
  "#b8962e",
  "#9c8c3a",
  "#7f8c4a",
  "#4f9a8f",
  "#2f8fa8",
  "#3f6fd1",
  "#5b55c9",
  "#7d4fb8",
  "#a04aa3",
  "#c2508b",
  "#6b7280",
];

export const REGION_COLORS: Record<Region, string> = {
  call: "#6b7280",
  header: "#2f6f73",
  body: "#b4532a",
  fill: "#7d4fb8",
  check: "#8a8f98",
};

export const REGION_LABELS: Record<Region, string> = {
  call: "Call (calibration)",
  header: "Header",
  body: "Phonemes",
  fill: "Exact text",
  check: "Error correction",
};
