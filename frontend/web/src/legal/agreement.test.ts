import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { AGREEMENT_TEXT, AGREEMENT_VERSION, agreementSha256 } from "./agreement";

const agreementPy = readFileSync(fileURLToPath(new URL("../../../../backend/lambda/contributions/contributions/agreement.py", import.meta.url)), "utf8");

describe("contributor agreement", () => {
  it("hashes the bundled text to the value the service accepts", async () => {
    const expected = createHash("sha256").update(AGREEMENT_TEXT, "utf8").digest("hex");
    expect(await agreementSha256()).toBe(expected);
    expect(agreementPy).toContain(`"${AGREEMENT_VERSION}": Agreement(`);
    expect(agreementPy).toContain(`sha256="${expected}"`);
  });
});
