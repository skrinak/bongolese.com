import { useEffect, useMemo, useState, type ReactNode } from "react";
import { browserFetchBytes, loadKit, type Kit } from "../audio/kit";
import { PhrasePlayer } from "../audio/player";
import { AppContext, type AppState, type Loopback } from "./appContext";

export function AppStateProvider({ children }: { children: ReactNode }) {
  const [kit, setKit] = useState<Kit | null>(null);
  const [kitError, setKitError] = useState<string | null>(null);
  const [loopback, setLoopback] = useState<Loopback | null>(null);

  useEffect(() => {
    let cancelled = false;
    loadKit(browserFetchBytes(import.meta.env.BASE_URL))
      .then((k) => {
        if (!cancelled) setKit(k);
      })
      .catch((error: unknown) => {
        if (!cancelled) setKitError(error instanceof Error ? error.message : String(error));
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const player = useMemo(() => (kit ? new PhrasePlayer(kit) : null), [kit]);
  const value = useMemo<AppState>(() => ({ kit, kitError, player, loopback, setLoopback }), [kit, kitError, player, loopback]);
  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}
