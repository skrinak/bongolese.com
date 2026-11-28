import { CssBaseline } from "@mui/material";
import { ThemeProvider } from "@mui/material/styles";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { HashRouter, Route, Routes } from "react-router";
import { AppShell } from "./components/AppShell";
import { ComposePage } from "./pages/ComposePage";
import { HelpPage } from "./pages/HelpPage";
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
        <HashRouter>
          <Routes>
            <Route element={<AppShell />}>
              <Route index element={<ComposePage />} />
              <Route path="listen" element={<ListenPage />} />
              <Route path="kit" element={<KitPage />} />
              <Route path="help" element={<HelpPage />} />
            </Route>
          </Routes>
        </HashRouter>
      </AppStateProvider>
    </ThemeProvider>
  </StrictMode>,
);
