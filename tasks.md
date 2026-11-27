# tasks.md

The in-flight work ledger. One of exactly three files at the repository root, because an agent loads
it every session — it answers "what is happening right now?"

**Keep it current or delete the stale parts.** A ledger nobody trusts is worse than no ledger: it
gets skimmed, and the skimming becomes a habit.

## Format

Section per workstream. Checkbox per task, with a status tag and a one-line outcome once done —
the outcome is the part future-you needs, not the checkbox.

```markdown
## <Workstream> — <what it delivers>

Tracking `decisions/YYYY-MM-DD - Design.md`. That record holds the full task detail
(verification criteria, dependencies, parallel markers); this file tracks section-level status.

- [x] 1. <Task> `[completed]` — <what actually happened, incl. anything surprising>
- [ ] 2. <Task> `[in-progress]`
- [ ] 3. <Task> `[pending]` [PARALLEL: 4]
- [ ] 4. **USER: <thing only a human can do>** `[pending — user-owned]`
```

## Conventions

- **Detail lives in `decisions/`, status lives here.** Do not duplicate a task list into both — they
  drift, and then neither is trusted.
- **Mark user-owned items explicitly.** Secret rotation, account provisioning, vendor approvals. They
  block, and an agent cannot clear them.
- **Archive completed workstreams into `decisions/` at release boundaries.** A finished ledger *is* a
  record; leaving it here makes root markdown grow without bound.
- **Never rename this file** — no `TASKS.md`, no `todo.md`. Root markdown is exactly three files.

---

## Getting started

- [x] 1. Rename the repo, directory and remote off `groundwork` onto the product name `[completed]` — published as `skrinak/bongolese.com`; `origin` points there
- [x] 2. Replace `README.md` with what this project actually is `[completed]`
- [x] 3. Write the opening brief and generate `docs/PRD.md` `[completed]` — written from research, not the ContextEng PRD prompt; four decisions (D1–D4) still open in it
- [ ] 4. Delete the buckets and code directories this project does not need `[pending]`
- [x] 5. Record the first architectural decision in `decisions/` `[completed]` — MUI v9 for the web client, `decisions/2026-11-27 - Use MUI v9 for the web client.md`
