import { createContext, useContext } from "react";
import type { Kit } from "../audio/kit";
import type { PhrasePlayer } from "../audio/player";
import type { PcmAudio } from "../audio/wav";

export interface Loopback {
  audio: PcmAudio;
  label: string;
}

export interface AppState {
  kit: Kit | null;
  kitError: string | null;
  player: PhrasePlayer | null;
  loopback: Loopback | null;
  setLoopback: (loopback: Loopback | null) => void;
}

export const AppContext = createContext<AppState | null>(null);

export function useAppState(): AppState {
  const state = useContext(AppContext);
  if (!state) throw new Error("useAppState must be used inside AppStateProvider");
  return state;
}
