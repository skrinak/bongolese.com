import agreementText from "@specs/legal/contributor-agreement.v1.md?raw";

export const AGREEMENT_VERSION = "1.0";
export const AGREEMENT_TEXT: string = agreementText;

export async function agreementSha256(): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(AGREEMENT_TEXT));
  return Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, "0")).join("");
}
