import { CssBaseline } from "@mui/material";
import { ThemeProvider } from "@mui/material/styles";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router";
import { AppShell } from "./components/AppShell";
import { ComposePage } from "./pages/ComposePage";
import { KitPage } from "./pages/KitPage";
import { ListenPage } from "./pages/ListenPage";
import { AppStateProvider } from "./state/AppStateProvider";
import { theme } from "./theme";

const root = document.getElementById("root");
if (!root) throw new Error("missing #root");

createRoot(root).render(
  <StrictMode>
    <ThemeProvider theme={theme} defaultMode="system">
      <CssBaseline enableColorScheme />
      <AppStateProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<AppShell />}>
              <Route index element={<ComposePage />} />
              <Route path="listen" element={<ListenPage />} />
              <Route path="kit" element={<KitPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AppStateProvider>
    </ThemeProvider>
  </StrictMode>,
);
