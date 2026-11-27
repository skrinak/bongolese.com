/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_G2P_BASE_URL?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
