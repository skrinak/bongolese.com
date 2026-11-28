import { AppBar, Box, Container, IconButton, Tab, Tabs, Toolbar, Tooltip, Typography } from "@mui/material";
import { useColorScheme } from "@mui/material/styles";
import DarkModeIcon from "@mui/icons-material/DarkMode";
import LightModeIcon from "@mui/icons-material/LightMode";
import { Link, Outlet, useLocation } from "react-router";

const TABS = [
  { to: "/", label: "Compose" },
  { to: "/listen", label: "Listen" },
  { to: "/kit", label: "Kit" },
  { to: "/help", label: "Help" },
];

export function AppShell() {
  const { pathname } = useLocation();
  const { mode, systemMode, setMode } = useColorScheme();
  const effective = mode === "system" ? systemMode : mode;
  const current = TABS.find((t) => t.to === pathname)?.to ?? "/";
  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "background.default" }}>
      <AppBar position="sticky" color="default" elevation={0} sx={{ borderBottom: 1, borderColor: "divider", bgcolor: "background.paper" }}>
        <Toolbar sx={{ gap: 2 }}>
          <Box component="img" src={`${import.meta.env.BASE_URL}icon.svg`} alt="" sx={{ width: 30, height: 30 }} />
          <Box sx={{ mr: "auto" }}>
            <Typography variant="h3" component="p" sx={{ lineHeight: 1.1 }}>
              Bongolese
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Text you can drum
            </Typography>
          </Box>
          <Tooltip title={effective === "dark" ? "Light mode" : "Dark mode"}>
            <IconButton onClick={() => { setMode(effective === "dark" ? "light" : "dark"); }} aria-label="Toggle colour mode">
              {effective === "dark" ? <LightModeIcon /> : <DarkModeIcon />}
            </IconButton>
          </Tooltip>
        </Toolbar>
        <Tabs value={current} variant="fullWidth" sx={{ maxWidth: 640, mx: "auto", width: "100%" }}>
          {TABS.map((t) => (
            <Tab key={t.to} value={t.to} label={t.label} component={Link} to={t.to} />
          ))}
        </Tabs>
      </AppBar>
      <Container maxWidth="lg" sx={{ py: 3, px: { xs: 2, sm: 3 } }}>
        <Outlet />
      </Container>
    </Box>
  );
}
