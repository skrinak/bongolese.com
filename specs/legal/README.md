# `specs/legal/` — legal texts that code reads

| File | Read by |
|---|---|
| `contributor-agreement.v1.md` | The web app renders it and accepts it on upload (`frontend/web/src/components/ContributorAgreement.tsx`). The contributions Lambda accepts only uploads whose `agreementSha256` matches it (`backend/lambda/contributions/contributions/agreement.py`), and a test checks that the hash there matches this file. |

A published version is never edited. A change becomes a new file (`contributor-agreement.v2.md`), a
new entry in `agreement.py`, and an app update. Uploads already made keep the version they
accepted.

These texts were drafted without legal review. Have a lawyer review them before relying on them
widely.
